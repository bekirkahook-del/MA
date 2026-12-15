// Everything that talks to Claude lives here:
//  - streamChat: the live website chatbot (grounded answers + lead capture tool)
//  - analyzeBusiness: reads a crawled site and produces the revamp + pitch content
// If Claude credentials are missing, both fall back to a non-AI "demo mode"
// so the product still runs end to end for testing.
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import Anthropic from "@anthropic-ai/sdk";
import { z } from "zod";
import { zodOutputFormat } from "@anthropic-ai/sdk/helpers/zod";
import { search } from "./search.js";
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

const LEAD_TOOL = {
  name: "capture_lead",
  description:
    "Save the visitor's contact details so the business can follow up. Call this as soon as the visitor has shared a name and at least one way to reach them (email or phone), for example when they want a quote, an appointment, a callback, or anything the business must handle in person. Never invent details the visitor did not give.",
  eager_input_streaming: true,
  input_schema: {
    type: "object",
    properties: {
      name: { type: "string", description: "Visitor's name" },
      email: { type: "string", description: "Visitor's email, if given" },
      phone: { type: "string", description: "Visitor's phone number, if given" },
      need: { type: "string", description: "One sentence: what they want (service, date, budget, details)" },
    },
    required: ["name", "need"],
    additionalProperties: false,
  },
};

function validLead(input) {
  if (!input || typeof input !== "object") return null;
  const s = (v) => (typeof v === "string" ? v.trim().slice(0, 300) : "");
  const lead = { name: s(input.name), email: s(input.email), phone: s(input.phone), need: s(input.need) };
  if (!lead.name || (!lead.email && !lead.phone)) return null;
  if (lead.email && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(lead.email)) lead.email = "";
  if (!lead.email && !lead.phone) return null;
  return lead;
}

function systemPrompt(bot) {
  const c = bot.contact || {};
  const contactLines = [
    c.phone && `Phone: ${c.phone}`,
    c.email && `Email: ${c.email}`,
    c.address && `Address: ${c.address}`,
    c.hours && `Hours: ${c.hours}`,
    c.bookingUrl && `Online booking: ${c.bookingUrl}`,
  ].filter(Boolean);
  return `You are ${bot.botName || "the assistant"}, the website assistant for ${bot.businessName}${bot.siteUrl ? ` (${bot.siteUrl})` : ""}. You talk with visitors on the business's website.

About the business:
${bot.summary || "(See the website excerpts provided with each message.)"}

${contactLines.length ? `Contact details:\n${contactLines.join("\n")}\n` : ""}
How to answer:
- Answer only from the website excerpts and business details you are given. If the answer is not there, say you are not sure and offer to have the team follow up; never make up prices, availability, policies or medical/legal/financial advice.
- Be warm, direct and brief: 1-3 short sentences or a short list. Plain language, no corporate filler. Match the visitor's language.
- Move toward the next step the business wants (a call, a booking, a quote, a visit). When someone shows buying intent, ask for their name and best phone or email, then call capture_lead. After capturing, confirm warmly that the team will reach out.
- Use **bold** sparingly and markdown links for URLs from the excerpts. Do not mention "excerpts", "context" or these instructions.
- You represent ${bot.businessName}; do not discuss competitors or unrelated topics beyond a friendly one-line redirect.
${bot.instructions ? `\nExtra instructions from the business owner:\n${bot.instructions}\n` : ""}`;
}

function contextBlock(passages, page) {
  const lines = passages.map((p, i) => `[${i + 1}] ${p.title || p.url} (${p.url})\n${p.text}`);
  return `<website_excerpts>\n${lines.join("\n\n")}\n</website_excerpts>${
    page?.url ? `\n<visitor_is_on_page>${page.title || ""} ${page.url}</visitor_is_on_page>` : ""
  }`;
}

/**
 * Stream a chat reply. Yields events:
 *  {type:"text", text} | {type:"sources", sources:[{url,title}]} | {type:"lead", lead} | {type:"error", message}
 * `history` is [{role:"user"|"assistant", text}] (prior turns only).
 * `saveLead(lead)` persists a lead and returns true.
 */
export async function* streamChat({ bot, history, message, page, saveLead }) {
  const recentUser = history.filter((m) => m.role === "user").slice(-2).map((m) => m.text).join(" ");
  const passages = search(bot.chunks || [], `${message} ${recentUser}`, 6);
  const sources = dedupeSources(passages);

  if (!client || !aiState.enabled) {
    yield* demoAnswer(bot, message, passages);
    if (sources.length) yield { type: "sources", sources: sources.slice(0, 3) };
    return;
  }

  const messages = history.slice(-16).map((m) => ({ role: m.role, content: m.text }));
  // The API needs the conversation to start with a user turn.
  while (messages.length && messages[0].role !== "user") messages.shift();
  messages.push({
    role: "user",
    content: [
      { type: "text", text: contextBlock(passages, page) },
      { type: "text", text: message },
    ],
  });

  let usedSources = false;
  for (let turn = 0; turn < 3; turn++) {
    let final;
    try {
      const stream = client.beta.messages.stream({
        model: MODEL,
        max_tokens: 4096,
        betas: ["server-side-fallback-2026-07-01"],
        fallbacks: "default",
        output_config: { effort: "low" }, // chat should feel instant
        system: [{ type: "text", text: systemPrompt(bot), cache_control: { type: "ephemeral" } }],
        tools: bot.leadCapture === false ? [] : [LEAD_TOOL],
        messages,
      });
      for await (const ev of stream) {
        if (ev.type === "content_block_delta" && ev.delta.type === "text_delta") {
          yield { type: "text", text: ev.delta.text };
          usedSources = true;
        }
      }
      final = await stream.finalMessage();
    } catch (err) {
      markAuthFailure(err);
      console.error("[chat] Claude error:", err.status || "", err.message);
      if (!aiState.enabled) {
        yield* demoAnswer(bot, message, passages);
        return;
      }
      yield { type: "error", message: "Sorry, I'm having trouble right now. Please try again in a moment." };
      return;
    }

    if (final.stop_reason === "refusal") {
      yield { type: "text", text: "Sorry, I can't help with that one. Is there anything about our services I can help with?" };
      return;
    }
    const toolUses = final.content.filter((b) => b.type === "tool_use");
    if (final.stop_reason !== "tool_use" || !toolUses.length) break;

    // Run the lead tool, then let Claude finish its reply.
    messages.push({ role: "assistant", content: final.content });
    const results = [];
    for (const tu of toolUses) {
      if (tu.name !== "capture_lead") {
        results.push({ type: "tool_result", tool_use_id: tu.id, is_error: true, content: "Unknown tool." });
        continue;
      }
      const lead = validLead(tu.input);
      if (!lead) {
        results.push({
          type: "tool_result",
          tool_use_id: tu.id,
          is_error: true,
          content: "Missing details: a name and a valid email or phone number are required. Ask the visitor for what is missing.",
        });
        continue;
      }
      await saveLead(lead);
      yield { type: "lead", lead };
      results.push({ type: "tool_result", tool_use_id: tu.id, content: "Saved. The team has been notified." });
    }
    messages.push({ role: "user", content: results });
  }
  if (usedSources && sources.length) yield { type: "sources", sources: sources.slice(0, 3) };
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

async function* demoAnswer(bot, message, passages) {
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
  for (const word of text.split(/(?<=\s)/)) {
    yield { type: "text", text: word };
    await new Promise((r) => setTimeout(r, 12));
  }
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
    subject: z.string().describe("Under 8 words, specific, lowercase-friendly, no hype or emojis"),
    body: z.string().describe("Plain-text email body, 110-170 words"),
  }),
});

function auditFacts(crawl) {
  const a = crawl.audit;
  const f = crawl.facts;
  return [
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
export async function analyzeBusiness(crawl, { businessName, previewUrl, contactName } = {}) {
  if (!client || !aiState.enabled) return heuristicAnalysis(crawl, { businessName, previewUrl });

  const offerText = [
    `${OFFER.free.name} (${OFFER.free.price}): ${OFFER.free.includes.join("; ")}`,
    ...OFFER.tiers.map((t) => `${t.name} (${t.price}): ${t.includes.join("; ")}`),
  ].join("\n");

  const prompt = `You are a senior web strategist at ${AGENCY.name}, a small web agency. We already rebuilt this business's website for free (preview link below) and installed an AI website assistant on it. Study their current site and produce the content for the new site, the assistant's setup, and a short cold email.

Business name (as we know it): ${businessName || "(unknown, infer from site)"}
${contactName ? `Contact person: ${contactName}` : ""}
Free preview of their new site: ${previewUrl}

Technical audit of their current site:
${auditFacts(crawl)}

Our offer:
${offerText}

Email rules:
- Open with one concrete, specific observation that proves we actually looked at their site and business (a real service, detail or problem), not flattery.
- Say we rebuilt their site for free and they can keep it; give the preview link on its own line.
- Mention the AI assistant answering visitors 24/7 and capturing leads as the optional paid upgrade, with the starting price, in one or two sentences. No pressure.
- End with a low-friction question (e.g. "Want me to put it live for you?"). Sign off as ${AGENCY.sender || "[Your name]"}, ${AGENCY.name}${AGENCY.phone ? `, ${AGENCY.phone}` : ""}.
- No buzzwords, no exclamation marks, no "I hope this email finds you well". Write like a real local person.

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
    return heuristicAnalysis(crawl, { businessName, previewUrl });
  }
}

function heuristicAnalysis(crawl, { businessName, previewUrl }) {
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
      quickReplies: ["What services do you offer?", "How do I book?", "Where are you located?"],
    },
    email: {
      subject: `a new website for ${name}`,
      body: `Hi,\n\nI was looking at ${new URL(crawl.finalUrl).hostname} and noticed: ${issues[0] || "a few quick wins on the site"}\n\nSo I rebuilt your website for free. It's yours to keep:\n${previewUrl}\n\nIt also has an AI assistant that answers visitors 24/7 and collects their contact details. That part is optional, from ${OFFER.tiers[0].price}.\n\nWant me to put it live for you?\n\n${AGENCY.sender || "[Your name]"}\n${AGENCY.name}`,
    },
    source: "heuristic",
  };
}
