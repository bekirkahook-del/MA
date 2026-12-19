// Checks the money side: follow-up timing and wording, monthly client reports, revenue totals,
// and the claim offer on preview sites. No server or network needed.
// Run: node test/sales-check.mjs
const { nextFollowup, followupDraft, followupsDue, monthlyReport, revenueSummary, planPrice } = await import("../src/sales.js");
const { renderSite } = await import("../src/sitebuilder.js");

let failed = 0;
const expect = (cond, what, detail = "") => {
  console.log(`  ${cond ? "PASS" : "FAIL"}  ${what}${cond ? "" : `  ${detail}`}`);
  if (!cond) failed++;
};
const DAY = 864e5;
const now = Date.parse("2026-12-15T15:00:00Z");
const ago = (d) => new Date(now - d * DAY).toISOString();

console.log("Follow-up timing");
const base = { id: "p1", status: "ready", emailStatus: "sent", businessName: "Bright Smile Dental", contactName: "Dr. Maria Lopez", previewUrl: "https://chat.example.com/preview/p1", email: { to: "frontdesk@brightsmile.test", subject: "a new website for Bright Smile" } };
expect(nextFollowup({ ...base, sentAt: ago(1) }, now)?.due === false, "not due 1 day after the pitch");
expect(nextFollowup({ ...base, sentAt: ago(3) }, now)?.n === 1 && nextFollowup({ ...base, sentAt: ago(3) }, now).due, "follow-up 1 due after 3 days");
expect(!nextFollowup({ ...base, sentAt: ago(9), followups: [{ n: 1, sentAt: ago(2) }] }, now).due, "follow-up 2 waits 4 days after follow-up 1");
expect(nextFollowup({ ...base, sentAt: ago(9), followups: [{ n: 1, sentAt: ago(5) }] }, now)?.n === 2, "follow-up 2 due after that");
expect(nextFollowup({ ...base, sentAt: ago(20), followups: [{ n: 1, sentAt: ago(15) }, { n: 2, sentAt: ago(10) }] }, now) === null, "stops after two follow-ups");
for (const st of ["replied", "claimed", "won", "lost", "draft"]) expect(nextFollowup({ ...base, emailStatus: st, sentAt: ago(10) }, now) === null, `no follow-up once ${st}`);
const due = followupsDue([{ ...base, id: "a", sentAt: ago(5) }, { ...base, id: "b", sentAt: ago(4), views: 3 }, { ...base, id: "c", sentAt: ago(1) }], now);
expect(due.length === 2 && due[0].p.id === "b", "due list puts people who opened the preview first", JSON.stringify(due.map((d) => d.p.id)));

console.log("Follow-up wording");
const f1 = followupDraft({ ...base, views: 2 }, 1);
expect(f1.body.startsWith("Hi Maria,"), "greets by first name without the title", f1.body.split("\n")[0]);
expect(/got a look/.test(f1.body) && f1.body.includes(base.previewUrl), "mentions they opened it and links the preview");
expect(f1.subject === "Re: a new website for Bright Smile", "replies in the same thread", f1.subject);
const f1b = followupDraft({ ...base, views: 0 }, 1);
expect(/got buried/.test(f1b.body), "unopened: resends the link instead");
const f2 = followupDraft({ ...base, seo: { issues: [{ id: "schema-business" }] } }, 2);
expect(/Last note/.test(f2.body) && /map results/.test(f2.body), "last note names their biggest SEO gap");
expect(!/\[[A-Z_ ]+\]|\{\{/.test(f1.body.replace("[Your name]", "")), "no unfilled template markers besides the sender name");

console.log("Monthly report");
const bot = { id: "b1", kind: "client", businessName: "Bright Smile Dental", contactName: "Maria Lopez", plan: "receptionist", seo: { audit: { score: 72, issues: [{ message: "Add an FAQ section Google can read." }] } } };
const at = (d, h) => new Date(2026, 10, d, h).toISOString(); // November 2026, local time
const convs = [
  { createdAt: at(3, 10), messages: [{ role: "user", text: "Do you take Delta Dental?" }, { role: "assistant", text: "Yes", rating: "up" }] },
  { createdAt: at(4, 21), messages: [{ role: "user", text: "Do you take Delta Dental?" }, { role: "assistant", text: "Yes" }] },
  { createdAt: at(9, 6), messages: [{ role: "user", text: "Can I book a cleaning Saturday?" }, { role: "assistant", text: "No", rating: "down" }] },
  { createdAt: new Date(2026, 9, 30).toISOString(), messages: [{ role: "user", text: "October question" }] },
];
const leads = [{ createdAt: at(4, 21), name: "Sam Rivera", need: "cleaning" }, { createdAt: new Date(2026, 11, 2).toISOString(), name: "December lead" }];
const r = monthlyReport(bot, { conversations: convs, leads, month: "2026-11" });
expect(r.numbers.conversations === 3 && r.numbers.leads === 1, "counts only that month", JSON.stringify(r.numbers));
expect(r.numbers.afterHours === 2, "counts after-hours chats (before 8am / after 6pm)", r.numbers.afterHours);
expect(r.numbers.helpfulRate === 50, "helpful rate from ratings");
expect(r.body.includes("Do you take Delta Dental? (2×)"), "lists the top question with its count");
expect(r.body.includes("Sam Rivera: cleaning"), "names the leads");
expect(r.body.includes("Can I book a cleaning Saturday?"), "lists questions being improved");
expect(r.body.includes("SEO score is 72/100") && /Growth plan/.test(r.body), "SEO line plus a Growth upsell on the base plan");
expect(r.subject.includes("November 2026"), "subject names the month", r.subject);
expect(!/Growth plan/.test(monthlyReport({ ...bot, plan: "growth" }, { conversations: convs, leads, month: "2026-11" }).body), "no upsell to clients already on Growth");

console.log("Revenue");
const bots = [
  { kind: "client", plan: "receptionist" },
  { kind: "client", plan: "growth" },
  { kind: "client", plan: "growth", monthly: 250 },
  { kind: "client", plan: "growth", billing: "paused" },
  { kind: "prospect", plan: "growth" },
];
expect(planPrice(bots[2]) === 250 && planPrice(bots[3]) === 0 && planPrice(bots[4]) === 0, "custom price wins; paused and prospects pay nothing");
const prospects = [
  { status: "ready", emailStatus: "draft" },
  { status: "ready", emailStatus: "sent", sentAt: ago(1), views: 1 },
  { status: "ready", emailStatus: "claimed", sentAt: ago(5), views: 4, claim: { plan: "growth", planName: "Growth", name: "Ann", at: ago(0) }, id: "c1", businessName: "Acme" },
  { status: "ready", emailStatus: "won", sentAt: ago(30), claim: { plan: "receptionist" } },
];
const rev = revenueSummary(bots, prospects, now);
expect(rev.mrr === 149 + 299 + 250 && rev.arr === rev.mrr * 12, `MRR ${rev.mrr}`);
expect(rev.payingClients === 3, "paying clients", rev.payingClients);
expect(rev.pipeline.sent === 3 && rev.pipeline.opened === 2 && rev.pipeline.claimed === 2 && rev.pipeline.won === 1, "pipeline funnel", JSON.stringify(rev.pipeline));
expect(rev.openClaims.length === 1 && rev.claimMrr === 299, "open claims and what they'd add");

console.log("Claim offer on the preview");
const A = {
  businessName: "Bright Smile Dental", industry: "Dentist", location: "Columbus, OH", oneLiner: "Family dentistry.",
  services: [{ name: "Cleanings", description: "Twice-yearly cleanings." }], differentiators: [], faq: [],
  contact: {}, revamp: { heroHeadline: "Healthy smiles", heroSubheadline: "Gentle care.", primaryCta: "Book a visit", aboutParagraph: "Since 1998." },
};
const preview = renderSite({ analysis: A, prospectId: "p_abc", botId: "", baseUrl: "https://chat.example.com", preview: true });
const live = renderSite({ analysis: A, prospectId: "p_abc", botId: "", baseUrl: "https://chat.example.com", preview: false });
expect(preview.includes('id="claim"') && preview.includes("https://chat.example.com/api/claim"), "preview has the claim form posting to our server");
expect(preview.includes("$149/mo") && preview.includes("$299/mo"), "shows the paid plans");
expect(!live.includes('id="claim"') && !live.includes("/api/claim"), "the site they keep has no sales form");

console.log(failed ? `\n${failed} failed` : "\nAll checks passed");
process.exit(failed ? 1 : 0);
