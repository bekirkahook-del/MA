// New-member deal code (Bekir, Dec 14, 2026): the deal only works with the account's own code from the email.
// Codes live in docs col "deal_code" (id = user id) written by the server only (uid null; users can't write uid-null rows),
// so a shared code fails for anyone else. A code is good for 14 days from when it was made.
import { SB_URL } from "./common.mjs";
import { svc } from "./mail.mjs";
import { randomBytes } from "node:crypto";
const DAYS = 14;
export const newCode = () => "NEW" + randomBytes(3).toString("hex").toUpperCase();
async function row(uid) {
  const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.deal_code&id=eq.${encodeURIComponent(uid)}&select=uid,data`, { headers: svc() });
  const j = r.ok ? await r.json() : []; return j[0] || null;
}
// Returns the account's code, making one if it has none yet.
export async function codeFor(uid) {
  const have = await row(uid); if (have && have.uid == null && have.data && have.data.code) return have.data.code;
  const code = newCode();
  const r = await fetch(`${SB_URL}/rest/v1/docs`, { method: "POST", headers: { ...svc(), Prefer: "return=minimal" },
    body: JSON.stringify({ col: "deal_code", id: uid, uid: null, data: { code, at: new Date().toISOString() }, updated_at: new Date().toISOString() }) });
  if (!r.ok) { const again = await row(uid); if (again && again.data && again.data.code) return again.data.code; throw new Error("deal_code write failed"); }
  return code;
}
export async function codeOk(uid, code, now = Date.now()) {
  if (typeof code !== "string" || !/^NEW[0-9A-F]{6}$/i.test(code.trim())) return false;
  const r = await row(uid); if (!r || r.uid != null || !r.data || !r.data.code) return false;
  return r.data.code === code.trim().toUpperCase() && now - Date.parse(r.data.at || 0) < DAYS * 864e5;
}
// For the unsubscribe link: true if this code belongs to this account (any age).
export async function codeOwns(uid, code) { const r = await row(uid); return !!(r && r.uid == null && r.data && r.data.code && r.data.code === String(code || "").toUpperCase()); }
