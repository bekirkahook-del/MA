// Web Associates send gate. node social/godsquad/webassociates/gate.mjs <draft.json>
// draft = { to, subject, body }. Exits 1 on any FAIL.
import { readFileSync } from "node:fs";
import { outreachWindow } from "../../../tools/bots/ops.mjs";
import { checkBook } from "../leads/score.mjs";
const here = new URL(".", import.meta.url);
const NEVER = ["tazetrick@gmail.com", "arthurlouisperon@gmail.com", "nicea777@outlook.com"];
export const MAX_PER_DAY = 10;
export function sentList(csv = readFileSync(new URL("sent.csv", here), "utf8")) {
  return csv.trim().split("\n").slice(1).map(l => { const [date, email, , status] = l.split(","); return { date, email: email.toLowerCase(), status }; });
}
const domain = e => e.split("@")[1];
const FREE = /^(gmail|yahoo|aol|outlook|hotmail|icloud|columbus\.rr)\.(com|net)$/;
export function gate(d, { now = new Date(), sent = sentList(), book } = {}) {
  const fails = [], to = (d.to || "").toLowerCase(), body = d.body || "";
  if (!outreachWindow(now).open) fails.push("outside Mon-Fri 9am-4pm ET");
  // No lead, no email: the address must be in Orion's book with 70+ and a reason seen this week.
  if (book) { const why = book(to); if (why) fails.push(why); }
  if (NEVER.includes(to)) fails.push("never-email list");
  if (sent.some(s => s.email === to)) fails.push("already emailed this address");
  if (!FREE.test(domain(to)) && sent.some(s => domain(s.email) === domain(to))) fails.push("already emailed this business (same domain)");
  if (sent.some(s => s.email === to && /bounce|optout|no thanks/i.test(s.status))) fails.push("bounced or opted out");
  const day = new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }).format(now);
  if (sent.filter(s => new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }).format(new Date(s.date)) === day).length >= MAX_PER_DAY) fails.push(`daily cap ${MAX_PER_DAY} reached`);
  if (/https?:\/\/|www\.|\.vercel\.app|\.com\b/i.test(body)) fails.push("link in body (Gmail wraps it in a google.com Redirect Notice); ask them to reply instead");
  if (!/80 W 11th Ave, Columbus, OH 43210/.test(body)) fails.push("missing postal address");
  if (!/no thanks/i.test(body)) fails.push("missing opt-out line");
  if (/^\s*(re|fwd?):/i.test(d.subject || "")) fails.push("fake Re:/Fwd: subject");
  if (body.trim().split(/\s+/).length > 120) fails.push("over 120 words with the footer");
  if (/—/.test(body)) fails.push("em dash");
  return { pass: !fails.length, fails };
}
if (import.meta.url === `file://${process.argv[1]}`) {
  const r = gate(JSON.parse(readFileSync(process.argv[2], "utf8")), { book: checkBook("webassociates") });
  console.log(r.pass ? "PASS" : "FAIL\n- " + r.fails.join("\n- ")); process.exit(r.pass ? 0 : 1);
}
