// Partner dashboard API (Bekir, Dec 16, 2026). Only a site account listed on the partner's server-side record can use it.
// POST {action:"status"|"onboard"|"dashboard"} with the usual Bearer token.
//  status    -> payout setup state, totals, recent signups (no buyer details), and it triggers a payout sweep when the account is ready
//  onboard   -> creates the partner's Stripe Express account (once) and returns the Stripe-hosted setup link (bank + ID details go to Stripe, never to us)
//  dashboard -> a one-time link into the partner's own Stripe Express dashboard (balance, payouts, bank)
//  attribute -> (Dec 22, 2026) any new account reports the partner link it came from; recorded once, first touch wins
//  overview  -> (owner only) every partner code with sign-ups, Pro conversions and earnings
//  status + as:<code> -> (owner only) view any partner's dashboard, read-only (no payout sweep)
import { json, getUser, stripe, SITE, hitLimit, tooMany, isOwnerUser } from "./_lib/common.mjs";
import { sendOne } from "./_lib/mail.mjs";
import { partnerForUser, findPartner, getPartnerRec, ensureAccount, connectState, payoutPartner, holdDays, claimPartner, attributeSignup, loadDashboard, loadOverview, connectIsOff, connectHealth, noteConnect } from "./_lib/partner.mjs";

// Tells the site inbox once when Stripe starts refusing partner payouts, so a partner never waits on a switch nobody knows about.
async function payoutsOff(p, e) {
  try {
    if (!(await noteConnect("off", e.message))) return;
    await sendOne({ to: "hello@mnaprep.com", subject: "Partner payouts are blocked: switch on Stripe Connect", html:
      `<p>${p.code} just tried to set up payouts and Stripe refused.</p><p>Fix: open <a href="https://dashboard.stripe.com/connect">dashboard.stripe.com/connect</a>, switch on Connect and finish the platform profile. Partners can then press Set up payouts again.</p>` });
  } catch (x) { console.error("partner payouts-off note", String(x)); }
}

export default async (req) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  const user = await getUser(req);
  if (!user || !user.id) return json(401, { error: "Sign in first" });
  if (!(await hitLimit("partner", user.id, 60, 3600))) return tooMany();
  const body = await req.json().catch(() => ({}));
  const { action } = body;
  // Sign-up attribution (Dec 22, 2026): needs no Stripe, answers the same way whatever happened (nothing to probe).
  if (action === "attribute") {
    if (!(await hitLimit("partner-attr", user.id, 10, 3600))) return tooMany();
    try { const r = await attributeSignup(user, body.code, body.src); return json(200, { ok: true, counted: !!r.ok }); }
    catch (e) { console.error("partner attribute", String(e)); return json(502, { error: "try later" }); }
  }
  const owner = await isOwnerUser(user);
  if (action === "overview") {
    if (!owner) return json(403, { error: "Owner only" });
    try { return json(200, { ok: true, partners: await loadOverview() }); }
    catch (e) { console.error("partner overview", String(e)); return json(502, { error: "Couldn't load partners." }); }
  }
  if (!(process.env.STRIPE_SECRET_KEY || process.env.STripeSecretKey)) return json(503, { error: "Payments aren't set up yet" });
  // Claim link (Dec 21, 2026): links a database code to this account, once. Tight limit: the token is the only secret.
  if (action === "claim") {
    if (!(await hitLimit("partner-claim", user.id, 10, 3600))) return tooMany();
    try {
      const r = await claimPartner(user, body.code, body.token);
      return r.ok ? json(200, { ok: true, code: r.code }) : json(r.why === "signin" ? 401 : 409, { error: r.error, code: "claim_" + r.why });
    } catch (e) { console.error("partner claim", String(e)); return json(502, { error: "Couldn't claim the code. Try again in a minute." }); }
  }
  // The owner can open any partner's dashboard read-only: /partner/?as=<code>
  const viewAs = owner && body.as ? await findPartner(body.as, true) : null;
  if (owner && body.as && !viewAs) return json(404, { error: "No partner with that code." });
  const p = viewAs || (await partnerForUser(user));
  if (viewAs && action !== "status") return json(403, { error: "Read-only view." });
  if (!p) return json(403, { error: "This page is for partners only.", code: "not_partner" });
  try {
    if (action === "onboard") {
      const acct = await ensureAccount(p, user);
      await noteConnect("on").catch((e) => console.error("partner connect note", String(e)));
      const st = await connectState(acct);
      if (st.detailsSubmitted && st.ready) return json(200, { ok: true, ready: true });
      const link = await stripe("POST", "account_links", { account: acct, type: "account_onboarding", refresh_url: `${SITE}/partner/?connect=refresh`, return_url: `${SITE}/partner/?connect=done` });
      return json(200, { ok: true, url: link.url });
    }
    if (action === "dashboard") {
      const rec = await getPartnerRec(p.code);
      if (!rec || !rec.acct) return json(409, { error: "Set up payouts first.", code: "no_account" });
      const st = await connectState(rec.acct);
      if (!st.detailsSubmitted) return json(409, { error: "Finish payout setup first.", code: "setup_incomplete" });
      const link = await stripe("POST", `accounts/${encodeURIComponent(rec.acct)}/login_links`);
      return json(200, { ok: true, url: link.url });
    }
    if (action === "status" || !action) {
      const rec = await getPartnerRec(p.code);
      const st = await connectState(rec && rec.acct);
      // If setup just finished, pay what's already past its hold right now instead of waiting for the hourly sweep.
      if (st.ready && !viewAs) await payoutPartner(p).catch((e) => console.error("partner sweep from status", String(e)));
      const dash = await loadDashboard(p);
      return json(200, {
        ok: true, viewAs: !!viewAs,
        partner: { code: p.code, name: p.name, percent: p.percent, payCents: p.payCents, holdDays: holdDays(p), paused: !!p.paused },
        connect: { off: !(rec && rec.acct) && (await connectHealth()).state === "off", state: st.state, ready: st.ready, needs: st.needs.length },
        signups: dash.totals.pro, paidCents: dash.totals.paidCents, holdCents: dash.totals.holdCents, readyCents: dash.totals.readyCents, sales: dash.sales,
        ...dash,
      });
    }
    return json(400, { error: "Unknown action" });
  } catch (e) {
    console.error("partner api", String(e));
    if (action === "onboard" && connectIsOff(e)) {
      await payoutsOff(p, e);
      return json(503, { error: "Payout setup isn't open on our side yet. Your code still works and everything you earn is saved. Please try again in a day or two.", code: "payouts_off" });
    }
    return json(502, { error: "Couldn't reach Stripe. Try again in a minute." });
  }
};
