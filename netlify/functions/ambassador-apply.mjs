// Campus ambassador applications (Dec 18, 2026). Same terms as the creator partner codes (see
// social/godsquad/growth/creator-partners.md): friends get 50% off the first month of Pro Monthly, the ambassador earns
// $2.50 per new paying member, paid after a 7-day hold. Nothing is created automatically: an application is saved
// (server-only doc ambassador_apps/<sha(email)>) and a code is added later with tools/add_partner.py.
// POST {name, email, school, grad, plan, code, hp}. No sign-in needed. Sends no email, so it can't be used to spam anyone.
import { json, SB_URL, hitLimit, tooMany, clientIp } from "./_lib/common.mjs";
import { isEmail, cleanText } from "./_lib/security.mjs";
import { svc, sha } from "./_lib/mail.mjs";

export const codeOk = (c) => /^[a-z][a-z0-9]{2,13}$/.test(c || "");
export function parseApp(b) {
  const email = String(b.email || "").trim().toLowerCase().slice(0, 200);
  const app = {
    name: cleanText(b.name, 60), email, school: cleanText(b.school, 80), grad: cleanText(b.grad, 4),
    plan: cleanText(b.plan, 500), code: String(b.code || "").trim().toLowerCase().replace(/[^a-z0-9]/g, "").slice(0, 14),
  };
  if (app.name.length < 2) return { error: "Please add your name." };
  if (!isEmail(email)) return { error: "Please enter a valid email." };
  if (app.school.length < 2) return { error: "Which school are you at?" };
  if (!/^20\d\d$/.test(app.grad)) return { error: "Pick your graduation year." };
  if (app.plan.length < 10) return { error: "Tell us in a sentence how you'd share it." };
  if (app.code && !codeOk(app.code)) return { error: "Codes are 3-14 letters and numbers, starting with a letter." };
  return { app };
}

export default async (req, context) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  let b; try { b = await req.json(); } catch (e) { return json(400, { error: "bad request" }); }
  if (b.hp) return json(200, { ok: true }); // honeypot
  if (!(await hitLimit("amb-ip", clientIp(req, context), 10, 3600))) return tooMany();
  const { app, error } = parseApp(b);
  if (error) return json(400, { error });
  const id = await sha(app.email);
  const r = await fetch(`${SB_URL}/rest/v1/docs?on_conflict=col,id`, {
    method: "POST", headers: { ...svc(), Prefer: "resolution=merge-duplicates,return=minimal" },
    body: JSON.stringify({ col: "ambassador_apps", id, uid: null, data: { ...app, status: "new", t: new Date().toISOString() }, updated_at: new Date().toISOString() }),
  }).catch(() => null);
  if (!r || !r.ok) return json(502, { error: "Couldn't save right now. Try again." });
  return json(200, { ok: true });
};
