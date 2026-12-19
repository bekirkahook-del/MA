// Pre-send deliverability check for outreach drafts.
// Nothing here sends mail. It looks at a draft (to, subject, body) plus how much
// has been sent recently and returns a list of problems that tend to get cold
// email blocked: dead domains, disguised or local links, burst sending,
// near-identical copies, missing sender address or opt-out line.
import dns from "node:dns/promises";
import net from "node:net";
import { isPrivateIp } from "./crawler.js";

export const DAILY_SEND_LIMIT = Math.max(1, Number(process.env.DAILY_SEND_LIMIT) || 25);
const BURST_WINDOW_MS = 10 * 60 * 1000;
const BURST_MAX = 3; // more than this many in 10 minutes looks like a blast

const SHORTENERS = new Set(["bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "rebrand.ly", "cutt.ly", "shorturl.at", "rb.gy", "tiny.cc"]);
const SPAM_PHRASES = [
  "act now", "100% free", "risk-free", "risk free", "guaranteed", "no obligation", "limited time", "click here",
  "buy now", "order now", "earn money", "make money", "cash bonus", "winner", "congratulations", "urgent",
  "double your", "best price", "special promotion", "once in a lifetime", "$$$", "100%",
];
const FREE_MAIL = new Set(["gmail.com", "googlemail.com", "yahoo.com", "hotmail.com", "outlook.com", "live.com", "aol.com", "icloud.com", "me.com", "msn.com", "proton.me", "protonmail.com"]);

// ---------------------------------------------------------------- recipient
const mxCache = new Map(); // domain -> { at, result }

async function lookupDomain(domain) {
  const hit = mxCache.get(domain);
  if (hit && Date.now() - hit.at < 30 * 60 * 1000) return hit.result;
  let result;
  try {
    const mx = await withTimeout(dns.resolveMx(domain), 4000);
    // RFC 7505 "null MX": the domain says it never accepts mail.
    if (mx.length === 1 && (mx[0].exchange === "" || mx[0].exchange === ".")) result = { status: "null-mx" };
    else if (mx.length) result = { status: "mx", hosts: mx.sort((a, b) => a.priority - b.priority).map((r) => r.exchange) };
  } catch (err) {
    if (err.code === "ENOTFOUND" || err.code === "ENODATA") result = null; // fall through to A lookup
    else result = { status: "unknown", error: err.code || err.message };
  }
  if (!result) {
    try {
      await withTimeout(dns.lookup(domain), 4000);
      result = { status: "a-only" }; // mail would go to the A record; often nobody is listening
    } catch (err) {
      result = err.code === "ENOTFOUND" ? { status: "no-domain" } : { status: "unknown", error: err.code || err.message };
    }
  }
  mxCache.set(domain, { at: Date.now(), result });
  return result;
}

function withTimeout(promise, ms) {
  return Promise.race([promise, new Promise((_, rej) => setTimeout(() => rej(Object.assign(new Error("timeout"), { code: "ETIMEOUT" })), ms))]);
}

async function checkRecipient(to, add) {
  const addr = String(to || "").trim();
  if (!addr) return add("block", "to-missing", "There's no recipient address yet.");
  if (/[,;\s]/.test(addr)) return add("block", "to-multiple", "Send to one address at a time. Several recipients on one cold email looks like a blast.");
  const m = addr.match(/^[^\s@]+@([^\s@]+\.[a-z]{2,})$/i);
  if (!m) return add("block", "to-invalid", `"${addr}" isn't a valid email address.`);
  const domain = m[1].toLowerCase();
  const local = addr.split("@")[0].toLowerCase();

  const r = await lookupDomain(domain);
  if (r.status === "no-domain") add("block", "to-no-domain", `The domain ${domain} doesn't exist, so this would bounce. Bounces hurt your sender reputation; find the right address first.`);
  else if (r.status === "null-mx") add("block", "to-null-mx", `${domain} is set up to refuse all email.`);
  else if (r.status === "a-only") add("warn", "to-no-mx", `${domain} has no mail server listed (no MX record). It will probably bounce.`);
  else if (r.status === "unknown") add("warn", "to-dns-unknown", `Couldn't confirm ${domain} receives email (${r.error}). Double-check the address.`);
  else add("ok", "to-mx", `${domain} accepts email.`);

  if (/\.(edu|ac\.[a-z]{2}|k12\.[a-z]{2}\.us)$/.test(domain) || /\.k12\./.test(domain)) {
    add("warn", "to-school", `${domain} is a school address. School mail servers often reject or quarantine outside senders; a contact form or a personal address usually works better.`);
  }
  if (/^(noreply|no-reply|donotreply|do-not-reply|postmaster|abuse|mailer-daemon)$/.test(local)) {
    add("block", "to-noreply", `${addr} is a no-reply or system address; nobody reads it.`);
  }
  if (FREE_MAIL.has(domain)) add("ok", "to-freemail", `${domain} is a big mailbox provider: it filters hard on content and volume, so the checks below matter most.`);
}

// ---------------------------------------------------------------- links
const URL_RE = /\b((?:https?:\/\/|www\.)[^\s<>"')\]]+)/gi;

export function extractLinks(text) {
  return [...String(text || "").matchAll(URL_RE)].map((m) => m[1].replace(/[.,;:!?]+$/, ""));
}

function hostOf(u) {
  try {
    return new URL(/^https?:/i.test(u) ? u : `http://${u}`).hostname.toLowerCase().replace(/^\[|\]$/g, "");
  } catch {
    return "";
  }
}

function isLocalHost(host) {
  if (!host) return false;
  if (host === "localhost" || host.endsWith(".localhost") || host.endsWith(".local") || host.endsWith(".test") || host.endsWith(".internal")) return true;
  if (net.isIP(host)) return isPrivateIp(host);
  return false;
}

function checkLinks(body, add, { publicUrl }) {
  const links = extractLinks(body);
  if (!links.length) add("ok", "links-none", "No links. Plain emails without links land in the inbox most often.");
  let bad = false;
  for (const link of links) {
    const host = hostOf(link);
    const short = link.length > 70 ? `${link.slice(0, 67)}...` : link;
    if (/(^|\.)google\.[a-z.]+$/.test(host) && /\/url\?/.test(link)) {
      bad = true;
      add("block", "link-redirect", `${short} is a Google redirect link, created when text is copied out of a Gmail message. Filters treat disguised links as phishing. Replace it with the real address.`);
    } else if (/safelinks\.protection\.outlook\.com|urldefense\.(com|proofpoint)|l\.facebook\.com|lnkd\.in/.test(host)) {
      bad = true;
      add("block", "link-redirect", `${short} is a wrapped tracking link copied from another email. Replace it with the real address.`);
    } else if (isLocalHost(host)) {
      bad = true;
      add("block", "link-local", `${short} points to this computer, so the recipient can't open it.${publicUrl && isLocalHost(hostOf(publicUrl)) ? " Put the app online and set PUBLIC_URL to its real https address first." : ""}`);
    } else if (SHORTENERS.has(host)) {
      bad = true;
      add("warn", "link-shortener", `${short} uses a link shortener. Spammers hide destinations this way; use the full address.`);
    } else if (/^http:\/\//i.test(link)) {
      bad = true;
      add("warn", "link-http", `${short} uses http instead of https. Use https:// if the site supports it.`);
    }
  }
  if (links.length > 3) add("warn", "links-many", `${links.length} links. Keep a cold email to one or two.`);
  else if (links.length && !bad) add("ok", "links-clean", `${links.length === 1 ? "The link is" : "Links are"} plain https.`);
}

// ---------------------------------------------------------------- content
function checkSubject(subject, add) {
  const s = String(subject || "").trim();
  if (!s) return add("block", "subject-missing", "The subject is empty.");
  if (s.length > 70) add("warn", "subject-long", "The subject is long. Keep it under about 60 characters.");
  if (/!{1,}/.test(s)) add("warn", "subject-exclaim", "Drop the exclamation mark from the subject.");
  if ((s.match(/\b[A-Z]{4,}\b/g) || []).length) add("warn", "subject-caps", "Avoid ALL-CAPS words in the subject.");
  if (/\$|\d{2,}/.test(s)) add("warn", "subject-numbers", "Numbers and prices in the subject read like a template; when many emails share that pattern, filters notice.");
  const hit = SPAM_PHRASES.find((w) => s.toLowerCase().includes(w));
  if (hit) add("warn", "subject-spammy", `"${hit}" in the subject is a common spam-filter trigger.`);
}

function checkBody(body, add, { sender }) {
  const b = String(body || "");
  if (!b.trim()) return add("block", "body-missing", "The message is empty.");
  // Template markers only: [Your name], {{first_name}}, <FIRST_NAME>, XXX. Real HTML tags like <div> are not placeholders.
  const placeholder = b.match(/\[(your name|name|company|first name|business)\]|\{\{[^}]*\}\}|\bXXX\b/i)
    || b.match(/<[A-Z][A-Z_ ]*_[A-Z_ ]*>|<(NAME|COMPANY|BUSINESS|CITY|FIRSTNAME)>/);
  if (placeholder) add("block", "body-placeholder", `There's an unfilled placeholder: ${placeholder[0]}.`);

  const words = b.split(/\s+/).filter(Boolean).length;
  if (words > 220) add("warn", "body-long", `${words} words. Cold emails under about 150 words get more replies and fewer spam flags.`);
  if (/!{2,}/.test(b)) add("warn", "body-exclaim", "Multiple exclamation marks look spammy.");
  if ((b.match(/\b[A-Z]{5,}\b/g) || []).length > 2) add("warn", "body-caps", "Several ALL-CAPS words. Write in normal case.");
  const hits = SPAM_PHRASES.filter((w) => b.toLowerCase().includes(w));
  if (hits.length) add("warn", "body-spammy", `Spam-trigger phrases: ${hits.slice(0, 4).map((h) => `"${h}"`).join(", ")}.`);

  const tail = b.slice(-400).toLowerCase();
  if (!/(not interested|unsubscribe|opt out|opt-out|won't email again|won't follow up|reply .{0,12}(no|stop))/i.test(tail)) {
    add("warn", "body-optout", "No opt-out line. Add something like: Not interested? Reply \"no\" and I won't email again.");
  } else add("ok", "body-optout", "Has an opt-out line.");
  // CAN-SPAM wants a valid postal address in commercial email.
  if (!/\d{2,6}\s+\w+.*\b(st|street|ave|avenue|rd|road|blvd|dr|drive|ln|lane|way|ct|court|pl|place|pkwy|suite|ste)\b/i.test(b) && !/\bP\.?\s?O\.?\s+Box\b/i.test(b)) {
    add("warn", "body-address", "No mailing address. US law (CAN-SPAM) requires one in commercial email; set AGENCY_ADDRESS so drafts include it.");
  } else add("ok", "body-address", "Has a mailing address.");
  if (sender && !b.includes(sender)) add("warn", "body-signature", `The signature doesn't include your name (${sender}).`);
}

// ---------------------------------------------------------------- volume & sameness
function shingles(text) {
  const w = String(text || "").toLowerCase().replace(/https?:\/\/\S+/g, " ").match(/[a-z0-9']+/g) || [];
  const set = new Set();
  for (let i = 0; i + 3 <= w.length; i++) set.add(w.slice(i, i + 3).join(" "));
  return set;
}

export function similarity(a, b) {
  const A = shingles(a);
  const B = shingles(b);
  if (!A.size || !B.size) return 0;
  let inter = 0;
  for (const x of A) if (B.has(x)) inter++;
  return inter / (A.size + B.size - inter);
}

function checkVolume(add, { sentTimes, now }) {
  const dayStart = new Date(now);
  dayStart.setHours(0, 0, 0, 0);
  const today = sentTimes.filter((t) => t >= dayStart.getTime()).length;
  const recent = sentTimes.filter((t) => now - t < BURST_WINDOW_MS).length;
  if (today >= DAILY_SEND_LIMIT) add("block", "volume-day", `You've marked ${today} emails sent today. Stop at ${DAILY_SEND_LIMIT} a day from one address, or Gmail starts blocking the account.`);
  else if (today >= Math.ceil(DAILY_SEND_LIMIT * 0.8)) add("warn", "volume-day", `${today} of ${DAILY_SEND_LIMIT} sent today. You're close to the safe daily limit.`);
  else add("ok", "volume-day", `${today} of ${DAILY_SEND_LIMIT} sent today.`);
  if (recent >= BURST_MAX) add("warn", "volume-burst", `${recent} sent in the last 10 minutes. Space them a few minutes apart; bursts are what got the last batch blocked.`);
  return { today, recent };
}

function checkSameness(body, add, { otherBodies }) {
  let close = 0;
  for (const other of otherBodies) if (similarity(body, other) >= 0.6) close++;
  if (close >= 2) add("warn", "body-duplicate", `This reads almost the same as ${close} other emails sent in the last day. Rewrite the opening around something specific to this business.`);
  else if (otherBodies.length) add("ok", "body-unique", "Different enough from your other recent emails.");
}

// ---------------------------------------------------------------- main
/**
 * @param {{to:string, subject:string, body:string}} draft
 * @param {{publicUrl?:string, sender?:string, sentTimes?:number[], otherBodies?:string[], now?:number}} ctx
 */
export async function checkDraft(draft, ctx = {}) {
  const checks = [];
  const add = (level, id, message) => checks.push({ level, id, message });
  const now = ctx.now ?? Date.now();
  await checkRecipient(draft.to, add);
  checkLinks(draft.body, add, ctx);
  checkSubject(draft.subject, add);
  checkBody(draft.body, add, ctx);
  const volume = checkVolume(add, { sentTimes: ctx.sentTimes || [], now });
  checkSameness(draft.body, add, { otherBodies: ctx.otherBodies || [] });
  const order = { block: 0, warn: 1, ok: 2 };
  checks.sort((a, b) => order[a.level] - order[b.level]);
  const blocks = checks.filter((c) => c.level === "block").length;
  const warns = checks.filter((c) => c.level === "warn").length;
  return {
    verdict: blocks ? "block" : warns ? "warn" : "ok",
    summary: blocks ? `${blocks} problem${blocks > 1 ? "s" : ""} will likely get this blocked or bounced` : warns ? `${warns} thing${warns > 1 ? "s" : ""} to fix before sending` : "Looks safe to send",
    checks,
    sentToday: volume.today,
    dailyLimit: DAILY_SEND_LIMIT,
  };
}

// Rewrites links that were copied out of Gmail/Outlook back to their real targets.
export function unwrapLinks(text) {
  return String(text || "").replace(URL_RE, (link) => {
    try {
      const u = new URL(/^https?:/i.test(link) ? link : `http://${link}`);
      const inner = /google\./.test(u.hostname) && u.pathname === "/url" ? u.searchParams.get("q") || u.searchParams.get("url")
        : /safelinks\.protection\.outlook\.com/.test(u.hostname) ? u.searchParams.get("url")
        : null;
      if (!inner || !/^https?:\/\//i.test(inner)) return link;
      return inner;
    } catch {
      return link;
    }
  });
}
