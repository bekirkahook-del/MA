// Everything that talks to Claude lives here:
//  - streamChat: the live website chatbot (grounded answers + lead capture tool)
//  - analyzeBusiness: reads a crawled site and produces the revamp + pitch content
// If Claude credentials are missing, both fall back to a non-AI "demo mode"
// so the product still runs end to end for testing.
import { seoSummaryLines } from "./seo.js";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import Anthropic from "@anthropic-ai/sdk";
import { z } from "zod";
import { zodOutputFormat } from "@anthropic-ai/sdk/helpers/zod";
import { search, tokenize } from "./search.js";
import { searchProducts, getProduct, relatedProducts, productForPage, productCard, productBrief, catalogSummary, formatPrice } from "./catalog.js";
import { OFFER, AGENCY } from "./offer.js";

const MODEL = process.env.CLAUDE_MODEL || "claude-opus-5-5";

let client = null;
let aiState = { enabled: true, reason: null };

// Credentials can come from env vars or from an `ant auth login` profile on disk.
function credentialsLikelyPresent() {
  const env = process.env;
  if (env.ANTHROPIC_API_KEY || env.ANTHROPIC_AUTH_TOKEN || env.ANTHROPIC_PROFILE || env.ANTHROPIC_FEDERATION_RULE_ID) return true;
  const home = os.homedir();
  const dirs = [env.XDG_CONFIG_HOME && path.join(env.XDG_CONFIG_HOME, "anthropic"), path.join(home, ".config", "anthropic"), env.APPDATA && path.join(env.APPDATA, "anthropic")];
  return dirs.some((d) => d && fs.existsSync(d));
}

if (!credentialsLikelyPresent()) {
  aiState = { enabled: false, reason: "No Claude credentials found. Set ANTHROPIC_API_KEY in .env or run `ant auth login`." };
} else {
  try {
    client = new Anthropic();
  } catch (err) {
    aiState = { enabled: false, reason: err.message };
  }
}

export function aiStatus() {
  return { ...aiState, model: MODEL };
}

function markAuthFailure(err) {
  const noCredentials = !(err instanceof Anthropic.APIError) && /api.?key|auth|credential/i.test(err?.message || "");
  if (noCredentials || err instanceof Anthropic.AuthenticationError || err instanceof Anthropic.PermissionDeniedError) {
    aiState = { enabled: false, reason: "Claude credentials were rejected. Set ANTHROPIC_API_KEY or run `ant auth login`." };
    return true;
  }
  return false;
}

// ---------------------------------------------------------------------------
// Chat
// ---------------------------------------------------------------------------

const CHAT_EFFORT = process.env.CHAT_EFFORT || "low"; // chat should feel instant
const MAX_TOOL_TURNS = 6;

const LEAD_TOOL = {
  name: "capture_lead",
  description:
    "Save the visitor's contact details so the business can follow up. Call this as soon as the visitor has shared a name and at least one way to reach them (email or phone), for example when they want a quote, an appointment, a callback, an order question, or anything the business must handle in person. Never invent details the visitor did not give.",
  eager_input_streaming: true,
  input_schema: {
    type: "object",
    properties: {
      name: { type: "string", description: "Visitor's name" },
      email: { type: "string", description: "Visitor's email, if given" },
      phone: { type: "string", description: "Visitor's phone number, if given" },
      need: { type: "string", description: "One sentence: what they want (service, product, date, budget, details)" },
    },
    required: ["name", "need"],
    additionalProperties: false,
  },
};

const SEARCH_TOOL = {
  name: "search_products",
  description:
    "Search the store's product catalog. Use it for every product question: finding items, checking what's in stock, comparing prices, finding gifts or alternatives. Returns matching products with id, price, stock and options. Search with the words a shopper would use (product type, material, use, color); if nothing fits, try again with broader or different words before concluding the store doesn't carry it.",
  eager_input_streaming: true,
  input_schema: {
    type: "object",
    properties: {
      query: { type: "string", description: "What to look for, e.g. 'waterproof hiking boots' or 'gift for a coffee lover'. Empty string to browse by price only." },
      max_price: { type: "number", description: "Only products at or under this price" },
      min_price: { type: "number", description: "Only products at or over this price" },
      on_sale_only: { type: "boolean", description: "Only products currently discounted (with a 'was' price)" },
      include_out_of_stock: { type: "boolean", description: "Also return sold-out products (default false)" },
      limit: { type: "integer", description: "How many results, 1-12 (default 8)" },
    },
    required: ["query"],
    additionalProperties: false,
  },
};

const DETAILS_TOOL = {
  name: "get_product",
  description:
    "Full details for one product: description, every option/variant with its price and stock, and a few related products that go well with it (for a helpful add-on suggestion). Use before answering detailed questions about a specific product.",
  eager_input_streaming: true,
  input_schema: {
    type: "object",
    properties: { product_id: { type: "string", description: "The product id from search_products" } },
    required: ["product_id"],
    additionalProperties: false,
  },
};

const SHOW_TOOL = {
  name: "show_products",
  description:
    "Show product cards in the chat: photo, name, price, stock, an option picker and an Add to cart button the visitor can tap. Call this whenever you recommend specific products (your 1-4 best picks, best first). The visitor sees the cards right below your message, so your text should say why each pick fits rather than repeating the card details.",
  eager_input_streaming: true,
  input_schema: {
    type: "object",
    properties: {
      product_ids: { type: "array", items: { type: "string" }, description: "Product ids from search_products or get_product, best first (1-4)" },
    },
    required: ["product_ids"],
    additionalProperties: false,
  },
};

function validLead(input) {
  if (!input || typeof input !== "object") return null;
  const s = (v) => (typeof v === "string" ? v.trim().slice(0, 300) : "");
  const lead = { name: s(input.name), email: s(input.email), phone: s(input.phone), need: s(input.need) };
  if (lead.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(lead.email)) lead.email = "";
  if (lead.phone && lead.phone.replace(/\D/g, "").length < 7) lead.phone = "";
  if (!lead.name || (!lead.email && !lead.phone)) return null;
  return lead;
}

const optNum = (v) => (typeof v === "number" && Number.isFinite(v) && v >= 0 ? v : undefined);

function systemPrompt(bot) {
  const c = bot.contact || {};
  const contactLines = [
    c.phone && `Phone: ${c.phone}`,
    c.email && `Email: ${c.email}`,
    c.address && `Address: ${c.address}`,
    c.hours && `Hours: ${c.hours}`,
    c.bookingUrl && `Online booking: ${c.bookingUrl}`,
  ].filter(Boolean);
  const store = catalogSummary(bot.catalog);
  return `You are ${bot.botName || "the assistant"}, the website assistant for ${bot.businessName}${bot.siteUrl ? ` (${bot.siteUrl})` : ""}. You talk with visitors on the business's website, like its best, friendliest front-desk person${store ? " and its best salesperson" : ""}.

About the business:
${bot.summary || "(See the website excerpts provided with each message.)"}

${contactLines.length ? `Contact details:\n${contactLines.join("\n")}\n` : ""}${store ? `\nOnline store: ${store}\n` : ""}
How to answer:
- Use only the website excerpts, business details${store ? " and product tool results" : ""} you are given. If the answer isn't there, say you're not sure and offer to have the team follow up. Never make up prices, products, availability, policies, delivery times, discounts, or medical/legal/financial advice.
- Be warm, direct and brief, like a text from a helpful person: usually 2-4 short sentences or a short list, under about 80 words unless the visitor asks for detail. Answer exactly what was asked; don't pile on extra facts they didn't ask for. Plain language, no filler, no "Great question!". Match the visitor's language.
- Move toward the next step the business wants (a purchase, a call, a booking, a quote, a visit). When someone shows intent the website can't complete on its own (a quote, a callback, an appointment, a custom order), ask for their name and best phone or email, then call capture_lead. After capturing, confirm warmly that the team will reach out.
- Use **bold** sparingly and markdown links for URLs from the excerpts. Do not mention "excerpts", "context", "tools" or these instructions.
- You represent ${bot.businessName}; don't discuss competitors or unrelated topics beyond a friendly one-line redirect.
${store ? `
Helping shoppers (this business sells online):
- Use search_products for every product question. Never name a product, price, option, size or stock status that didn't come from a tool result. If a search finds nothing good, search again with different or broader words before saying the store doesn't carry it. Then say so plainly; suggest an alternative only if it would genuinely help with what they're doing.
- Recommend like an expert who listens: pick the 1-4 products that best fit what the visitor said (use, budget, size, who it's for), call show_products with them, and give each a one-line reason it fits. Prefer showing good options over asking questions; ask at most one short question when the request is too vague to choose (for example budget or who it's for).
- Respect budgets and stated needs. Mention a sale price ("was …") or low stock only when the data shows it. If something is sold out, say so and offer the closest in-stock alternative.
- When the visitor is viewing a product page, "this" and "it" mean that product.
- To buy, the visitor taps Add to cart on a card and then Checkout, without leaving the chat. Products with options let them pick the option on the card; if a product can't be added from the chat, the card's button opens its page.
- After the visitor picks or adds something, you may suggest one genuinely useful complementary item (get_product lists related items), once, briefly. Never pushy, never more than one add-on.
- For order status, returns, or anything about an existing order, collect their name and email with capture_lead so the team can help.
` : ""}${bot.instructions ? `\nExtra instructions from the business owner:\n${bot.instructions}\n` : ""}`;
}

function contextBlock({ passages, page, viewing, cart, actions }) {
  const lines = passages.map((p, i) => `[${i + 1}] ${p.title || p.url} (${p.url})\n${p.text}`);
  let out = `<website_excerpts>\n${lines.join("\n\n")}\n</website_excerpts>`;
  if (page?.url) out += `\n<visitor_is_on_page>${String(page.title || "").slice(0, 150)} ${String(page.url).slice(0, 300)}</visitor_is_on_page>`;
  if (viewing) out += `\n<product_on_this_page>${JSON.stringify({ ...productBrief(viewing), options: (viewing.variants || []).slice(0, 30).map((v) => `${v.title}${v.price != null ? ` ${formatPrice(v.price, viewing.currency)}` : ""}${v.inStock === false ? " (sold out)" : ""}`) })}</product_on_this_page>`;
  if (cart?.length) out += `\n<visitor_cart>${cart.map((i) => `${i.quantity} × ${i.title}${i.price != null ? ` (${formatPrice(i.price, i.currency)})` : ""}`).join("; ")}</visitor_cart>`;
  if (actions?.length) out += `\n<visitor_actions_since_last_message>${actions.join("; ")}</visitor_actions_since_last_message>`;
  return out;
}

/**
 * Stream a chat reply. Yields events:
 *  {type:"text", text} | {type:"products", products:[card]} | {type:"sources", sources:[{url,title}]}
 *  | {type:"lead", lead} | {type:"error", message}
 * `history` is [{role:"user"|"assistant", text}] (prior turns only).
 * `saveLead(lead)` persists a lead. `signal` aborts the Claude request if the visitor goes away.
 */
export async function* streamChat({ bot, history, message, page, cart, actions, saveLead, signal }) {
  const products = bot.catalog?.products || [];
  const recentUser = history.filter((m) => m.role === "user").slice(-2).map((m) => m.text).join(" ");
  const passages = search(bot.chunks || [], `${message} ${recentUser}`, 6);
  const sources = dedupeSources(passages);
  const viewing = productForPage(products, page?.url);

  if (!client || !aiState.enabled) {
    yield* demoAnswer(bot, message, passages, products);
    if (sources.length) yield { type: "sources", sources: sources.slice(0, 3) };
    return;
  }

  const tools = [];
  if (products.length) tools.push(SEARCH_TOOL, DETAILS_TOOL, SHOW_TOOL);
  if (bot.leadCapture !== false) tools.push(LEAD_TOOL);

  const messages = history.slice(-20).map((m) => ({ role: m.role, content: m.text }));
  // The API needs the conversation to start with a user turn and alternate roles.
  while (messages.length && messages[0].role !== "user") messages.shift();
  messages.push({
    role: "user",
    content: [
      { type: "text", text: contextBlock({ passages, page, viewing, cart, actions }) },
      { type: "text", text: message },
    ],
  });

  let wroteText = false;
  let replyText = "";
  let usedKnowledge = false;
  const shown = new Set();

  for (let turn = 0; turn < MAX_TOOL_TURNS; turn++) {
    let final;
    let turnStarted = false;
    try {
      const stream = client.beta.messages.stream(
        {
          model: MODEL,
          max_tokens: 4096,
          betas: ["server-side-fallback-2026-07-01"],
          fallbacks: "default",
          output_config: { effort: CHAT_EFFORT },
          system: [{ type: "text", text: systemPrompt(bot), cache_control: { type: "ephemeral" } }],
          ...(tools.length ? { tools } : {}),
          messages,
        },
        { signal },
      );
      for await (const ev of stream) {
        if (ev.type === "content_block_delta" && ev.delta.type === "text_delta" && ev.delta.text) {
          // Keep the replies from separate tool turns as separate paragraphs.
          if (!turnStarted && wroteText) yield { type: "text", text: "\n\n" };
          turnStarted = true;
          wroteText = true;
          replyText += ev.delta.text;
          yield { type: "text", text: ev.delta.text };
        }
      }
      final = await stream.finalMessage();
    } catch (err) {
      if (signal?.aborted) return;
      markAuthFailure(err);
      console.error("[chat] Claude error:", err.status || "", err.message);
      if (!aiState.enabled) {
        yield* demoAnswer(bot, message, passages, products);
        return;
      }
      yield { type: "error", message: "Sorry, I'm having trouble right now. Please try again in a moment." };
      return;
    }

    if (final.stop_reason === "refusal") {
      if (!wroteText) yield { type: "text", text: "Sorry, I can't help with that one. Is there anything else about us I can help with?" };
      return;
    }
    const toolUses = final.content.filter((b) => b.type === "tool_use");
    if (final.stop_reason !== "tool_use" || !toolUses.length) {
      usedKnowledge = true;
      break;
    }

    messages.push({ role: "assistant", content: final.content });
    const results = [];
    for (const tu of toolUses) {
      const r = await runTool(tu, { bot, products, saveLead, shown });
      for (const ev of r.events || []) yield ev;
      results.push({ type: "tool_result", tool_use_id: tu.id, content: r.content, ...(r.isError ? { is_error: true } : {}) });
    }
    messages.push({ role: "user", content: results });
    if (turn === MAX_TOOL_TURNS - 2) {
      // Last round: make sure the visitor gets a written answer rather than another tool call.
      results.push({ type: "text", text: "Now reply to the visitor." });
    }
  }
  if (!wroteText && !shown.size) {
    yield { type: "text", text: "Sorry, I couldn't finish that one. Could you ask it another way, or leave your name and number and the team will help?" };
    return;
  }
  if (usedKnowledge && wroteText && !shown.size) {
    const used = sourcesUsed(replyText, passages);
    if (used.length) yield { type: "sources", sources: used };
  }
}

// Link only the pages the answer actually drew on: the ones sharing the most distinctive words with the reply.
function sourcesUsed(reply, passages) {
  const words = new Set(tokenize(reply).filter((w) => w.length > 3 && !/^\d+$/.test(w)));
  if (words.size < 4) return [];
  const best = new Map();
  for (const p of passages) {
    const pw = new Set(tokenize(p.text));
    let hit = 0;
    for (const w of words) if (pw.has(w)) hit++;
    const score = hit / words.size;
    if (score > (best.get(p.url)?.score || 0)) best.set(p.url, { url: p.url, title: p.title || p.url, score });
  }
  const ranked = [...best.values()].sort((a, b) => b.score - a.score);
  const top = ranked[0]?.score || 0;
  return ranked.filter((r) => r.score >= 0.3 && r.score >= top * 0.75).slice(0, 2).map(({ url, title }) => ({ url, title }));
}

export async function runTool(tu, { products, saveLead, shown }) {
  const input = tu.input && typeof tu.input === "object" ? tu.input : null;
  const fail = (msg) => ({ isError: true, content: msg });
  if (!input) return fail("INVALID_JSON: the tool input was not a valid object. Try again.");

  if (tu.name === "capture_lead") {
    const lead = validLead(input);
    if (!lead) return fail("Missing details: a name and a valid email or phone number are required. Ask the visitor for what is missing.");
    try {
      await saveLead(lead);
    } catch (err) {
      // Don't break the whole reply: tell the model so it can give the visitor another way to reach the team.
      console.error("[chat] saving lead failed:", err.message);
      return fail("Saving the details failed on our side. Apologize briefly and give the visitor the business's phone or email (from the business info) so they can reach the team directly.");
    }
    return { content: "Saved. The team has been notified and will follow up.", events: [{ type: "lead", lead }] };
  }

  if (!products.length) return fail("This business has no online product catalog.");

  if (tu.name === "search_products") {
    if (typeof input.query !== "string") return fail("query must be a string.");
    const limit = Number.isInteger(input.limit) ? Math.min(Math.max(input.limit, 1), 12) : 8;
    const { total, results } = searchProducts(products, {
      query: input.query.slice(0, 200),
      maxPrice: optNum(input.max_price),
      minPrice: optNum(input.min_price),
      inStockOnly: input.include_out_of_stock !== true,
      onSaleOnly: input.on_sale_only === true,
      limit,
    });
    if (!results.length) return { content: JSON.stringify({ total_matches: 0, results: [], tip: "No match. Try broader or different words, or drop the price filter." }) };
    return { content: JSON.stringify({ total_matches: total, results: results.map(productBrief) }) };
  }

  if (tu.name === "get_product") {
    const p = getProduct(products, input.product_id);
    if (!p) return fail("Unknown product_id. Use an id from search_products.");
    return {
      content: JSON.stringify({
        ...productBrief(p),
        description: (p.description || "").slice(0, 900),
        url: p.url,
        options: (p.variants || []).slice(0, 40).map((v) => ({ option: v.title, price: v.price == null ? undefined : formatPrice(v.price, p.currency), in_stock: v.inStock ?? "unknown" })),
        can_add_to_cart_from_chat: Boolean(p.cart),
        related: relatedProducts(products, p.id, 4).map((r) => ({ id: r.id, name: r.name, price: formatPrice(r.price, r.currency) })),
      }),
    };
  }

  if (tu.name === "show_products") {
    const ids = Array.isArray(input.product_ids) ? input.product_ids.filter((x) => typeof x === "string").slice(0, 6) : [];
    const found = [...new Set(ids)].map((id) => getProduct(products, id)).filter(Boolean).filter((p) => !shown.has(p.id));
    if (!found.length) return fail(ids.length ? "None of those ids exist. Use ids from search_products." : "product_ids must be a non-empty array.");
    for (const p of found) shown.add(p.id);
    return {
      content: `Shown to the visitor as cards: ${found.map((p) => p.name).join("; ")}.`,
      events: [{ type: "products", products: found.map(productCard) }],
    };
  }

  return fail(`Unknown tool ${tu.name}.`);
}

function dedupeSources(passages) {
  const seen = new Set();
  const out = [];
  for (const p of passages) {
    if (seen.has(p.url)) continue;
    seen.add(p.url);
    out.push({ url: p.url, title: p.title || p.url });
  }
  return out;
}

async function* demoAnswer(bot, message, passages, products = []) {
  const typeOut = async function* (text) {
    for (const word of text.split(/(?<=\s)/)) {
      yield { type: "text", text: word };
      await new Promise((r) => setTimeout(r, 12));
    }
  };
  if (products.length) {
    const { results } = searchProducts(products, { query: message, limit: 3 });
    if (results.length && searchProducts(products, { query: message }).total < products.length) {
      yield* typeOut(`Here are a few options from our store:\n\n_(Demo mode: connect Claude for full AI answers.)_`);
      yield { type: "products", products: results.map(productCard) };
      return;
    }
  }
  const lead = /(price|quote|cost|book|appointment|call me|contact|hire|estimate|available)/i.test(message);
  const best = passages[0];
  let text;
  if (best) {
    const snippet = best.text.replace(/^## .*\n/, "").split("\n").filter((l) => l.length > 30).slice(0, 2).join(" ");
    text = `Here's what I found on our site: ${snippet.slice(0, 320)}${snippet.length > 320 ? "…" : ""}`;
  } else {
    text = `Thanks for reaching out to ${bot.businessName}!`;
  }
  if (lead) text += `\n\nWant someone from the team to follow up? Just share your **name** and **phone or email**.`;
  text += `\n\n_(Demo mode: connect Claude for full AI answers.)_`;
  yield* typeOut(text);
}

// ---------------------------------------------------------------------------
// Business analysis for the free-website pitch
// ---------------------------------------------------------------------------

const AnalysisSchema = z.object({
  businessName: z.string(),
  industry: z.string().describe("e.g. 'family dental practice', 'HVAC contractor'"),
  location: z.string().describe("City/area served, or empty string if unknown"),
  oneLiner: z.string().describe("What they do, for whom, in one plain sentence"),
  summaryForChatbot: z.string().describe("6-12 sentence factual briefing for a chatbot: services, prices if stated, policies, service area, hours, differentiators. Only facts found on the site."),
  services: z.array(z.object({ name: z.string(), description: z.string() })).describe("3-8 real services from the site"),
  differentiators: z.array(z.string()).describe("3-5 real reasons to choose them, from the site"),
  contact: z.object({ phone: z.string(), email: z.string(), address: z.string(), hours: z.string(), bookingUrl: z.string() }).describe("Empty strings for anything not found"),
  siteIssues: z.array(z.string()).describe("3-5 specific, verifiable problems with their current website, each one sentence, citing the evidence (e.g. 'No way to book online: visitors must call during business hours.'). Kind, not insulting."),
  revamp: z.object({
    heroHeadline: z.string().describe("Max 9 words, benefit-led, specific to them"),
    heroSubheadline: z.string().describe("One sentence"),
    primaryCta: z.string().describe("2-4 words, e.g. 'Book a cleaning'"),
    aboutParagraph: z.string(),
    faq: z.array(z.object({ q: z.string(), a: z.string() })).describe("4-6 questions customers really ask this kind of business, answered only from site facts"),
    brandColorHex: z.string().describe("A fitting brand color like #1f6feb, ideally their existing one"),
  }),
  chatbot: z.object({
    botName: z.string().describe("A friendly assistant name, e.g. 'Ava from Smile Dental'"),
    greeting: z.string().describe("Short first message, specific to them"),
    quickReplies: z.array(z.string()).describe("3-4 short buttons visitors would tap, e.g. 'Do you take my insurance?'"),
  }),
  email: z.object({
    subject: z.string().describe("Under 8 words, specific, lowercase-friendly, no hype, emojis, numbers or prices"),
    body: z.string().describe("Plain-text email body, 110-170 words"),
  }),
});

function auditFacts(crawl, catalog) {
  const a = crawl.audit;
  const f = crawl.facts;
  const store = catalogSummary(catalog);
  return [
    store ? `Online store: yes (${catalog.platform}). ${store}` : "Online store: none found",
    `Homepage URL: ${crawl.finalUrl}`,
    `HTTPS: ${a.https ? "yes" : "NO"}`,
    `Homepage response time: ${a.homepageLoadMs} ms, HTML size ${a.homepageSizeKb} KB`,
    `Mobile viewport tag: ${a.mobileViewportTag ? "present" : "MISSING (site likely not mobile-friendly)"}`,
    `Meta description: ${a.metaDescription ? "present" : "MISSING"}`,
    `Title tag: ${a.titleTag || "MISSING"}`,
    `H1 headings on homepage: ${a.h1Count}`,
    `Images without alt text: ${a.imagesWithoutAlt} of ${a.imageCount}`,
    `Copyright year in footer: ${a.copyrightYear || "not found"}`,
    `Platform: ${a.platform}`,
    `Live chat on site: ${a.hasLiveChat ? "yes" : "no"}`,
    `Online booking link: ${a.hasOnlineBooking ? "yes" : "no"}`,
    `Emails found: ${f.emails.join(", ") || "none"}; phones found: ${f.phones.join(", ") || "none"}`,
    `Pages crawled: ${a.pagesFound}`,
    ...seoSummaryLines(crawl.seo),
    `Today's date: ${new Date().toISOString().slice(0, 10)}`,
  ].join("\n");
}

function siteDump(crawl, budget = 60000) {
  let out = "";
  for (const p of crawl.pages) {
    const piece = `\n\n===== PAGE: ${p.title} (${p.url}) =====\n${p.text}`;
    if (out.length + piece.length > budget) {
      out += piece.slice(0, Math.max(0, budget - out.length));
      break;
    }
    out += piece;
  }
  return out;
}

/** Analyze a crawled site. Returns the AnalysisSchema shape (AI or heuristic). */
export async function analyzeBusiness(crawl, { businessName, previewUrl, contactName, catalog } = {}) {
  const isStore = Boolean(catalog?.products?.length);
  if (!client || !aiState.enabled) return heuristicAnalysis(crawl, { businessName, previewUrl, isStore });

  const offerText = [
    `${OFFER.free.name} (${OFFER.free.price}): ${OFFER.free.includes.join("; ")}`,
    ...OFFER.tiers.map((t) => `${t.name} (${t.price}): ${t.includes.join("; ")}`),
  ].join("\n");

  const prompt = `You are a senior web strategist at ${AGENCY.name}, a small web agency. We already rebuilt this business's website for free (preview link below) and installed an AI website assistant on it. Study their current site and produce the content for the new site, the assistant's setup, and a short cold email.

Business name (as we know it): ${businessName || "(unknown, infer from site)"}
${contactName ? `Contact person: ${contactName}` : ""}
Free preview of their new site: ${previewUrl}

Technical audit of their current site:
${auditFacts(crawl, catalog)}

Our offer:
${offerText}

Email rules:
- Open with one concrete, specific observation that proves we actually looked at their site and business (a real service, detail or problem), not flattery.
- Say we rebuilt their site for free and they can keep it; give the preview link on its own line.
- If the audit shows real SEO gaps (no business structured data, missing title or description, no sitemap, blocked from search), mention the single biggest one in plain words and that the new site fixes it ("so you show up when people search for a dentist in Springfield"). No jargon, no score.
- Mention the AI assistant answering visitors 24/7 and capturing leads as the optional paid upgrade, with the starting price, in one or two sentences. No pressure.${isStore ? "\n- They sell online: frame the assistant as a shopping assistant that finds the right product for each visitor (use one of their real products as the example) and lets them add it to the cart right in the chat, so fewer shoppers leave without buying." : ""}
- End with a low-friction question (e.g. "Want me to put it live for you?"). Sign off as ${AGENCY.sender || "[Your name]"}, ${AGENCY.name}${AGENCY.phone ? `, ${AGENCY.phone}` : ""}.
- No buzzwords, no exclamation marks, no "I hope this email finds you well". Write like a real local person.
- Deliverability: the preview link is the only link, written out in full. No numbers, prices or ALL-CAPS in the subject. No spam phrases ("free!!", "act now", "guaranteed", "100%"). Don't add an address or opt-out line; we append those.

Ground every claim about the business in the site content below. Where a fact is missing, leave it empty rather than guessing.

Their current website content:${siteDump(crawl)}`;

  try {
    const res = await client.messages.parse({
      model: MODEL,
      max_tokens: 16000,
      output_config: { effort: "medium", format: zodOutputFormat(AnalysisSchema) },
      messages: [{ role: "user", content: prompt }],
    });
    if (res.stop_reason === "refusal" || !res.parsed_output) throw new Error(`analysis not returned (${res.stop_reason})`);
    return { ...res.parsed_output, source: "claude" };
  } catch (err) {
    markAuthFailure(err);
    console.error("[analyze] Claude error, using heuristic analysis:", err.message);
    return heuristicAnalysis(crawl, { businessName, previewUrl, isStore });
  }
}

function heuristicAnalysis(crawl, { businessName, previewUrl, isStore = false }) {
  const f = crawl.facts;
  const a = crawl.audit;
  const name = businessName || f.title.split(/[|\-–—:]/)[0].trim() || new URL(crawl.finalUrl).hostname;
  const services = f.h2s.slice(0, 6).map((h) => ({ name: h, description: "" }));
  const issues = [];
  if (!a.mobileViewportTag) issues.push("The site has no mobile viewport tag, so it likely displays poorly on phones.");
  if (!a.metaDescription) issues.push("The homepage has no meta description, which hurts how it shows up on Google.");
  if (!a.hasOnlineBooking) issues.push("There's no online booking: visitors have to call during business hours.");
  if (!a.hasLiveChat) issues.push("There's no way to get a quick answer on the site after hours.");
  if (a.copyrightYear && a.copyrightYear < new Date().getFullYear() - 1) issues.push(`The footer still says ${a.copyrightYear}, which makes the site look unmaintained.`);
  if (!a.https) issues.push("The site isn't on HTTPS, so browsers mark it as 'Not secure'.");
  const firstText = crawl.pages[0]?.text.split("\n").filter((l) => l.length > 60).slice(0, 4).join(" ") || "";
  return {
    businessName: name,
    industry: "local business",
    location: "",
    oneLiner: f.description || firstText.slice(0, 160),
    summaryForChatbot: `${f.description} ${firstText}`.trim().slice(0, 1200),
    services: services.length ? services : [{ name: "Our services", description: f.description }],
    differentiators: [],
    contact: { phone: f.phones[0] || "", email: f.emails[0] || "", address: "", hours: "", bookingUrl: "" },
    siteIssues: issues.slice(0, 5),
    revamp: {
      heroHeadline: f.h1s[0] || name,
      heroSubheadline: f.description || "",
      primaryCta: "Get in touch",
      aboutParagraph: firstText.length > 500 ? firstText.slice(0, 500).replace(/[^.!?]*$/, "") || firstText.slice(0, 500) : firstText,
      faq: [],
      brandColorHex: /^#[0-9a-f]{6}$/i.test(f.themeColor || "") ? f.themeColor : "#2457ff",
    },
    chatbot: {
      botName: `${name} Assistant`,
      greeting: `Hi! I'm the ${name} assistant. Ask me anything about our services.`,
      quickReplies: isStore
        ? ["Help me find a gift", "What's on sale?", "Help me choose the right size", "Shipping and returns"]
        : ["What services do you offer?", "How do I book?", "Where are you located?"],
    },
    email: {
      subject: `a new website for ${name}`,
      body: `Hi,\n\nI was looking at ${new URL(crawl.finalUrl).hostname} and noticed: ${issues[0] || "a few quick wins on the site"}\n\nSo I rebuilt your website for free. It's yours to keep:\n${previewUrl}\n\nIt also has an AI assistant that answers visitors 24/7 and collects their contact details. That part is optional, from ${OFFER.tiers[0].price}.\n\nWant me to put it live for you?\n\n${AGENCY.sender || "[Your name]"}\n${AGENCY.name}`,
    },
    source: "heuristic",
  };
}
