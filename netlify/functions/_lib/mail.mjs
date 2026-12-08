// Email helpers: subscriber storage (Supabase docs, col "subscribers", server-only) and sending via Resend.
import { SB_URL, SITE } from "./common.mjs";
import { isEmail } from "./security.mjs";

const key = () => process.env.SUPABASE_SERVICE_ROLE_KEY_good || process.env.SUPABASE_SERVICE_ROLE_KEY || "";
export const svc = () => { const k = key(); return { apikey: k, "Content-Type": "application/json", ...(k.startsWith("eyJ") ? { Authorization: `Bearer ${k}` } : {}) }; };
export const FROM = () => process.env.MAIL_FROM || "M&A Prep <hello@mnaprep.com>";
// postal address, required by US law (CAN-SPAM) on marketing email. MAIL_ADDRESS overrides; the fallback is the address already published on /privacy and /terms.
export const ADDRESS = () => (process.env.MAIL_ADDRESS || "").trim() || "80 W 11th Ave, Columbus, OH 43085, USA";

export async function sha(s) {
  const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("").slice(0, 32);
}
export const rand = () => [...crypto.getRandomValues(new Uint8Array(16))].map(x => x.toString(16).padStart(2, "0")).join("");

export async function getSub(id) {
  const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.subscribers&id=eq.${id}&select=data`, { headers: svc() });
  const rows = r.ok ? await r.json() : [];
  return rows[0] ? rows[0].data : null;
}
export async function putSub(id, data) {
  const r = await fetch(`${SB_URL}/rest/v1/docs?on_conflict=col,id`, {
    method: "POST", headers: { ...svc(), Prefer: "resolution=merge-duplicates,return=minimal" },
    body: JSON.stringify({ col: "subscribers", id, uid: null, data, updated_at: new Date().toISOString() }),
  });
  if (!r.ok) throw new Error("save failed " + r.status + " " + (await r.text()));
}
export async function activeSubs() {
  const out = []; let from = 0;
  for (;;) {
    const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.subscribers&select=id,data&order=id`, { headers: { ...svc(), Range: `${from}-${from + 999}` } });
    const rows = r.ok ? await r.json() : [];
    // Only rows the server itself created count: signed-up-by-form subscribers have a 32-hex id and token. Anything else
    // in this collection (e.g. a signed-in user's own settings doc) is never emailed by the weekly send.
    rows.forEach(x => { const d = x.data; if (d && d.status === "active" && /^[a-f0-9]{32}$/.test(x.id) && /^[a-f0-9]{32}$/.test(d.token || "") && isEmail(d.email)) out.push({ ...d, id: x.id }); });
    if (rows.length < 1000) break; from += 1000;
  }
  return out;
}

export const unsubUrl = s => `${SITE}/.netlify/functions/unsubscribe?id=${s.id}&t=${s.token}`;

// Simple, mobile-friendly email shell. body = inner HTML.
export function shell(body, s) {
  const addr = ADDRESS();
  return `<!doctype html><html><body style="margin:0;background:#EEF1F5;font-family:Arial,Helvetica,sans-serif;color:#13203B">
<div style="max-width:560px;margin:0 auto;padding:24px 16px">
<div style="font-weight:900;letter-spacing:.06em;font-size:22px;margin-bottom:14px">M<span style="color:#2448D8">&amp;</span>A Prep</div>
<div style="background:#fff;border:1px solid #D3D9E4;border-radius:14px;padding:22px 20px;font-size:16px;line-height:1.55">${body}</div>
<p style="font-size:14px;margin:14px 0 0;text-align:center"><a href="${SITE}/discord" style="color:#2448D8;font-weight:bold">💬 Join the M&amp;A Prep Discord</a>: daily questions, deal alerts and application alerts</p>
<p style="font-size:13px;margin:8px 0 0;text-align:center"><a href="${SITE}/youtube" style="color:#4A5672">YouTube</a> · <a href="${SITE}/tiktok" style="color:#4A5672">TikTok</a> · <a href="${SITE}/instagram" style="color:#4A5672">Instagram</a> · <a href="${SITE}/pinterest" style="color:#4A5672">Pinterest</a></p>
<p style="font-size:12px;color:#4A5672;line-height:1.5;margin-top:16px">You're getting this because you signed up at mnaprep.com.
<a href="${unsubUrl(s)}" style="color:#4A5672">Unsubscribe</a>${addr ? `<br>${addr.replace(/[<>&]/g, "")}` : ""}</p>
</div></body></html>`;
}

export async function send(list) { // list of {to, subject, html, s}
  const k = process.env.RESEND_API_KEY; if (!k) throw new Error("RESEND_API_KEY not set");
  for (let i = 0; i < list.length; i += 100) {
    const batch = list.slice(i, i + 100).map(m => ({
      from: FROM(), to: [m.to], subject: m.subject, html: m.html,
      headers: { "List-Unsubscribe": `<${unsubUrl(m.s)}>`, "List-Unsubscribe-Post": "List-Unsubscribe=One-Click" },
    }));
    const r = await fetch("https://api.resend.com/emails/batch", { method: "POST", headers: { Authorization: `Bearer ${k}`, "Content-Type": "application/json" }, body: JSON.stringify(batch) });
    if (r.ok) continue;
    // One bad address makes Resend reject the whole batch (Dec 6 2026: a non-ASCII address blocked every Sunday email).
    // Fall back to one-by-one so the good ones still go out, and only throw if every single send failed.
    console.error("batch send failed", r.status, (await r.text()).slice(0, 300), "- retrying one by one");
    let okCount = 0;
    for (const m of batch) {
      const one = await fetch("https://api.resend.com/emails", { method: "POST", headers: { Authorization: `Bearer ${k}`, "Content-Type": "application/json" }, body: JSON.stringify(m) }).catch(() => null);
      if (one && one.ok) okCount++; else console.error("send skipped", m.to[0], one ? one.status : "network");
    }
    if (!okCount) throw new Error("send failed: no message in the batch could be sent");
  }
}

// The address on file for an account, straight from Supabase Auth (never from a user-writable document). null unless confirmed.
export async function confirmedEmail(uid) {
  if (!/^[0-9a-f-]{36}$/i.test(String(uid))) return null;
  const r = await fetch(`${SB_URL}/auth/v1/admin/users/${uid}`, { headers: svc(), signal: AbortSignal.timeout(8000) }).catch(() => null);
  if (!r || !r.ok) return null;
  const u = await r.json();
  return u && u.email && (u.email_confirmed_at || u.confirmed_at) ? u.email : null;
}

// One-off account email (receipts, plan confirmations). Not marketing, so no unsubscribe link or list headers.
export async function sendOne({ to, subject, html }) {
  const k = process.env.RESEND_API_KEY; if (!k) throw new Error("RESEND_API_KEY not set");
  if (!isEmail(to)) throw new Error("bad recipient");
  const r = await fetch("https://api.resend.com/emails", { method: "POST", headers: { Authorization: `Bearer ${k}`, "Content-Type": "application/json" },
    body: JSON.stringify({ from: FROM(), to: [to], subject, html }), signal: AbortSignal.timeout(10000) });
  if (!r.ok) throw new Error("send failed " + r.status + " " + (await r.text()));
}

// Sign-in / password links made server-side and sent through Resend (Supabase's built-in mailer is capped at a few emails an hour).
// type: "magiclink" (one-tap sign in) or "recovery" (sign in, then set a password). Returns null if the account doesn't exist.
// Same as actionLink, plus the one-time code Supabase makes with every link (email_otp). Students can type the
// code instead of tapping the link, which helps when the link opens in the wrong browser or app on a phone.
export async function actionLinkCode(type, email, redirect) {
  const r = await fetch(`${SB_URL}/auth/v1/admin/generate_link`, { method: "POST", headers: svc(), signal: AbortSignal.timeout(8000),
    body: JSON.stringify({ type, email, redirect_to: redirect || SITE, options: { redirect_to: redirect || SITE } }) }).catch(() => null);
  if (!r || !r.ok) return null;
  const j = await r.json(), pr = j.properties || {};
  const h = j.hashed_token || pr.hashed_token;
  const link = h ? `${SITE}/?th=${encodeURIComponent(h)}&tt=${type === "recovery" ? "recovery" : "magiclink"}` : (j.action_link || pr.action_link || null);
  const code = String(j.email_otp || pr.email_otp || "");
  return link ? { link, code: /^\d{6,10}$/.test(code) ? code : "" } : null;
}
export async function actionLink(type, email, redirect) {
  const r = await fetch(`${SB_URL}/auth/v1/admin/generate_link`, { method: "POST", headers: svc(), signal: AbortSignal.timeout(8000),
    body: JSON.stringify({ type, email, redirect_to: redirect || SITE, options: { redirect_to: redirect || SITE } }) }).catch(() => null);
  if (!r || !r.ok) return null;
  const j = await r.json();
  /* Link to our own page with the token hash instead of Supabase's one-time verify URL. Email scanners
     (school Outlook "Safe Links", antivirus) open links to check them, which used up the one-time token before
     the student clicked. They don't run page scripts, so the token now survives until the real click:
     js/backend.js redeems it with verifyOtp. Falls back to Supabase's own link if no hash came back. */
  const h = j.hashed_token || (j.properties && j.properties.hashed_token);
  if (h) return `${SITE}/?th=${encodeURIComponent(h)}&tt=${type === "recovery" ? "recovery" : "magiclink"}`;
  return j.action_link || (j.properties && j.properties.action_link) || null;
}
export function plainMail(title, bodyHtml, foot) {
  return `<!doctype html><html><body style="margin:0;background:#EEF1F5;font-family:Arial,Helvetica,sans-serif;color:#13203B">
<div style="max-width:560px;margin:0 auto;padding:24px 16px">
<div style="font-weight:900;letter-spacing:.06em;font-size:22px;margin-bottom:14px">M<span style="color:#2448D8">&amp;</span>A Prep</div>
<div style="background:#fff;border:1px solid #D3D9E4;border-radius:14px;padding:22px 20px;font-size:16px;line-height:1.55">
<h1 style="font-size:22px;margin:0 0 10px">${title}</h1>${bodyHtml}</div>
<p style="font-size:12px;color:#4A5672;line-height:1.5;margin-top:16px;text-align:center">${foot || "You're getting this because someone asked to sign in to M&amp;A Prep with this email. If it wasn't you, ignore it."}</p>
</div></body></html>`;
}
export const btn = (href, t) => `<a href="${href}" style="display:inline-block;background:#2448D8;color:#fff;text-decoration:none;font-weight:bold;padding:13px 22px;border-radius:10px">${t}</a>`;
