// The money side: follow-ups that turn previews into clients, monthly reports that keep
// clients paying, and revenue totals for the dashboard. Everything here produces drafts
// and numbers only; nothing is ever sent from here.
import { AGENCY, PLANS, planById } from "./offer.js";
import { formatPrice } from "./catalog.js";

const DAY = 864e5;
export const FOLLOWUP_GAPS = [3, 4]; // days after the pitch, then after follow-up 1
const CLOSED = new Set(["replied", "claimed", "won", "lost"]);

const firstName = (name) => {
  const n = String(name || "").trim().replace(/^(dr|mr|mrs|ms|miss)\.?\s+/i, "");
  return n ? n.split(/\s+/)[0] : "";
};

// Which follow-up (1 or 2) a prospect is due for, and when. null when none is due or ever will be.
export function nextFollowup(p, now = Date.now()) {
  if (p.status !== "ready" || p.emailStatus !== "sent" || !p.sentAt || CLOSED.has(p.emailStatus)) return null;
  const done = (p.followups || []).filter((f) => f.sentAt);
  if (done.length >= FOLLOWUP_GAPS.length) return null;
  const last = done.length ? Date.parse(done[done.length - 1].sentAt) : Date.parse(p.sentAt);
  const dueAt = last + FOLLOWUP_GAPS[done.length] * DAY;
  return { n: done.length + 1, dueAt: new Date(dueAt).toISOString(), due: now >= dueAt };
}

export function followupsDue(prospects, now = Date.now()) {
  return prospects
    .map((p) => ({ p, f: nextFollowup(p, now) }))
    .filter((x) => x.f?.due)
    .sort((a, b) => (b.p.views || 0) - (a.p.views || 0) || Date.parse(a.f.dueAt) - Date.parse(b.f.dueAt));
}

// Short, personal follow-up written from what we know: did they open the preview, what's the biggest gap.
export function followupDraft(p, n) {
  const hi = firstName(p.contactName) ? `Hi ${firstName(p.contactName)},` : "Hi,";
  const biz = p.businessName || "your business";
  const link = p.previewUrl;
  const sign = [AGENCY.sender || "[Your name]", AGENCY.name].join("\n");
  const subject = /^re:/i.test(p.email?.subject || "") ? p.email.subject : `Re: ${p.email?.subject || `a new website for ${biz}`}`;
  const viewed = (p.views || 0) > 0;
  const gap = (p.seo?.issues || []).find((i) => ["schema-business", "mobile", "https", "desc-missing", "title-missing", "noindex"].includes(i.id));
  const gapLine = gap ? {
    "schema-business": "One thing worth knowing: Google can't read your address, hours and phone from the current site, which is a big part of showing up in map results. The new one fixes that.",
    mobile: "One thing worth knowing: the current site doesn't adjust to phones, and most of your visitors are on one. The new one does.",
    https: "One thing worth knowing: browsers mark the current site \"Not secure\". The new one is secure by default.",
    "desc-missing": "One thing worth knowing: the current site gives Google no description to show under your name in results. The new one does.",
    "title-missing": "One thing worth knowing: the current homepage has no title, so Google has little to show for it. The new one fixes that.",
    noindex: "One thing worth knowing: the current homepage tells Google not to list it at all. The new one is set up to be found.",
  }[gap.id] : "";

  let body;
  if (n === 1) {
    body = [
      hi, "",
      viewed
        ? `Following up on the new website I made for ${biz}. I saw the preview got a look, so I wanted to ask: is there anything you'd like changed before it goes live?`
        : `Following up on the new website I made for ${biz}, in case my last email got buried. Here it is again:`,
      "", link, "",
      "If you'd like to keep it, there's a short form at the bottom of the page. The site itself stays free.",
      "", sign,
    ];
  } else {
    body = [
      hi, "",
      `Last note from me about ${biz}'s new site. ${gapLine}`.trim(),
      "", `I'll keep the preview up for another two weeks: ${link}`, "",
      "If the timing isn't right, no problem at all. Thanks for taking a look.",
      "", sign,
    ];
  }
  return { n, subject, body: body.join("\n").replace(/\n{3,}/g, "\n\n") };
}

// ---------------------------------------------------------------- monthly client report
export function monthRange(month) {
  const m = /^(\d{4})-(\d{2})$/.exec(month || "");
  const d = m ? new Date(Number(m[1]), Number(m[2]) - 1, 1) : new Date(new Date().getFullYear(), new Date().getMonth() - 1, 1);
  const start = new Date(d.getFullYear(), d.getMonth(), 1);
  const end = new Date(d.getFullYear(), d.getMonth() + 1, 1);
  return { start, end, key: `${start.getFullYear()}-${String(start.getMonth() + 1).padStart(2, "0")}`, label: start.toLocaleString("en-US", { month: "long", year: "numeric" }) };
}

export function monthlyReport(bot, { conversations, leads, month } = {}) {
  const r = monthRange(month);
  const inMonth = (t) => { const x = Date.parse(t); return x >= r.start.getTime() && x < r.end.getTime(); };
  const convs = conversations.filter((c) => inMonth(c.createdAt));
  const ls = leads.filter((l) => inMonth(l.createdAt));
  const visitorMsgs = convs.reduce((n, c) => n + c.messages.filter((m) => m.role === "user").length, 0);
  const afterHours = convs.filter((c) => { const h = new Date(c.createdAt).getHours(); return h < 8 || h >= 18; }).length;
  const events = convs.flatMap((c) => c.events || []);
  const adds = events.filter((e) => e.type === "add_to_cart");
  const value = {};
  for (const e of adds) if (e.price != null) value[e.currency || "USD"] = (value[e.currency || "USD"] || 0) + e.price * (e.quantity || 1);
  const valueText = Object.entries(value).map(([c, v]) => formatPrice(Math.round(v * 100) / 100, c)).join(" + ");
  const rated = convs.flatMap((c) => c.messages.filter((m) => m.rating));
  const helpful = rated.length ? Math.round((rated.filter((m) => m.rating === "up").length / rated.length) * 100) : null;

  const counts = new Map();
  for (const c of convs) for (const m of c.messages) {
    if (m.role !== "user") continue;
    const k = m.text.trim().replace(/\s+/g, " ").slice(0, 90);
    if (k.length >= 6) counts.set(k.toLowerCase(), { q: k, n: (counts.get(k.toLowerCase())?.n || 0) + 1 });
  }
  const top = [...counts.values()].sort((a, b) => b.n - a.n).slice(0, 5);
  const unhappy = convs.flatMap((c) => {
    const out = [];
    c.messages.forEach((m, i) => { if (m.rating === "down") { const q = c.messages.slice(0, i).reverse().find((x) => x.role === "user"); if (q) out.push(q.text.slice(0, 90)); } });
    return out;
  }).slice(0, 3);

  const hi = `Hi${bot.contactName ? ` ${firstName(bot.contactName)}` : ""},`;
  const lines = [
    hi, "",
    `Here's what your website assistant did in ${r.label}.`, "",
    `- ${convs.length} conversation${convs.length === 1 ? "" : "s"} with visitors (${visitorMsgs} questions answered)`,
    afterHours ? `- ${afterHours} of them outside business hours, when nobody could have picked up the phone` : null,
    `- ${ls.length} new lead${ls.length === 1 ? "" : "s"} with contact details${ls.length ? ":" : ""}`,
    ...ls.slice(0, 10).map((l) => `    ${l.name}${l.need ? `: ${l.need.slice(0, 80)}` : ""}`),
    adds.length ? `- ${adds.length} add${adds.length === 1 ? "" : "s"} to cart straight from the chat${valueText ? ` (${valueText} in products)` : ""}` : null,
    helpful != null ? `- Visitors rated ${helpful}% of rated answers helpful` : null,
    "",
    top.length ? "What visitors asked about most:" : null,
    ...top.map((t) => `- ${t.q}${t.n > 1 ? ` (${t.n}×)` : ""}`),
    top.length ? "" : null,
    unhappy.length ? "Questions we're improving answers for:" : null,
    ...unhappy.map((q) => `- ${q}`),
    unhappy.length ? "" : null,
    bot.seo?.audit ? `Your site's SEO score is ${bot.seo.audit.score}/100${bot.seo.audit.issues[0] ? `. Top item to fix: ${bot.seo.audit.issues[0].message}` : "."}` : null,
    bot.seo?.audit ? "" : null,
    (bot.plan || "receptionist") === "receptionist"
      ? "Want us to turn your top questions into new pages on your site and work on your Google ranking? That's part of our Growth plan; just reply and I'll set it up."
      : "Reply with anything you'd like added or changed on the site this month.",
    "", [AGENCY.sender || "[Your name]", AGENCY.name].join("\n"),
  ].filter((l) => l !== null);
  return {
    month: r.key,
    label: r.label,
    subject: `${bot.businessName}: your website assistant in ${r.label}`,
    body: lines.join("\n"),
    numbers: { conversations: convs.length, questions: visitorMsgs, afterHours, leads: ls.length, addToCarts: adds.length, cartValue: valueText, helpfulRate: helpful },
  };
}

// ---------------------------------------------------------------- revenue
export function planPrice(bot) {
  if (bot.kind !== "client" || bot.billing === "paused") return 0;
  if (Number.isFinite(bot.monthly) && bot.monthly > 0) return bot.monthly;
  return planById(bot.plan)?.monthly || 0;
}

export function revenueSummary(bots, prospects, now = Date.now()) {
  const clients = bots.filter((b) => b.kind === "client");
  const paying = clients.filter((b) => planPrice(b) > 0);
  const mrr = paying.reduce((n, b) => n + planPrice(b), 0);
  const ready = prospects.filter((p) => p.status === "ready");
  const sent = ready.filter((p) => p.sentAt || ["sent", "replied", "claimed", "won", "lost"].includes(p.emailStatus));
  const opened = sent.filter((p) => (p.views || 0) > 0);
  const claimed = prospects.filter((p) => p.claim);
  const won = prospects.filter((p) => p.emailStatus === "won");
  const openClaims = claimed.filter((p) => p.emailStatus === "claimed");
  // What the claims would add if every one of them pays for the plan they picked.
  const claimMrr = openClaims.reduce((n, p) => n + (planById(p.claim.plan)?.monthly || 0), 0);
  return {
    mrr,
    arr: mrr * 12,
    payingClients: paying.length,
    clients: clients.length,
    byPlan: PLANS.filter((p) => p.monthly).map((p) => ({ id: p.id, name: p.name, count: paying.filter((b) => (b.plan || "") === p.id).length })),
    pipeline: {
      ready: ready.length,
      drafts: ready.filter((p) => p.emailStatus === "draft").length,
      sent: sent.length,
      opened: opened.length,
      claimed: claimed.length,
      won: won.length,
      openRate: sent.length ? Math.round((opened.length / sent.length) * 100) : null,
      claimRate: sent.length ? Math.round((claimed.length / sent.length) * 100) : null,
    },
    openClaims: openClaims.map((p) => ({ id: p.id, businessName: p.businessName, plan: p.claim.planName, name: p.claim.name, at: p.claim.at })),
    claimMrr,
    followupsDue: followupsDue(prospects, now).map(({ p, f }) => ({ id: p.id, businessName: p.businessName, n: f.n, views: p.views || 0 })),
  };
}
