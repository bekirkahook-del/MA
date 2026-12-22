// Partner dashboard API (Bekir, Dec 16, 2026). Only a site account listed on the partner's server-side record can use it.
// POST {action:"status"|"onboard"|"dashboard"} with the usual Bearer token.
//  status    -> payout setup state, totals, recent signups (no buyer details), and it triggers a payout sweep when the account is ready
//  onboard   -> creates the partner's Stripe Express account (once) and returns the Stripe-hosted setup link (bank + ID details go to Stripe, never to us)
//  dashboard -> a one-time link into the partner's own Stripe Express dashboard (balance, payouts, bank)
import { json, getUser, stripe, SITE, hitLimit, tooMany } from "./_lib/common.mjs";
import { partnerForUser, getPartnerRec, ensureAccount, connectState, listSales, summarize, payoutPartner, holdDays, claimPartner } from "./_lib/partner.mjs";

export default async (req) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  if (!(process.env.STRIPE_SECRET_KEY || process.env.STripeSecretKey)) return json(503, { error: "Payments aren't set up yet" });
  const user = await getUser(req);
  if (!user || !user.id) return json(401, { error: "Sign in first" });
  if (!(await hitLimit("partner", user.id, 60, 3600))) return tooMany();
  const body = await req.json().catch(() => ({}));
  const { action } = body;
  // Claim link (Dec 21, 2026): links a database code to this account, once. Tight limit: the token is the only secret.
  if (action === "claim") {
    if (!(await hitLimit("partner-claim", user.id, 10, 3600))) return tooMany();
    try {
      const r = await claimPartner(user, body.code, body.token);
      return r.ok ? json(200, { ok: true, code: r.code }) : json(r.why === "signin" ? 401 : 409, { error: r.error, code: "claim_" + r.why });
    } catch (e) { console.error("partner claim", String(e)); return json(502, { error: "Couldn't claim the code. Try again in a minute." }); }
  }
  const p = await partnerForUser(user);
  if (!p) return json(403, { error: "This page is for partners only.", code: "not_partner" });
  try {
    if (action === "onboard") {
      const acct = await ensureAccount(p, user);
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
      if (st.ready) await payoutPartner(p).catch((e) => console.error("partner sweep from status", String(e)));
      const sum = summarize(await listSales(p.code));
      return json(200, {
        ok: true,
        partner: { code: p.code, name: p.name, percent: p.percent, payCents: p.payCents, holdDays: holdDays(p) },
        connect: { state: st.state, ready: st.ready, needs: st.needs.length },
        ...sum,
      });
    }
    return json(400, { error: "Unknown action" });
  } catch (e) {
    console.error("partner api", String(e));
    return json(502, { error: "Couldn't reach Stripe. Try again in a minute." });
  }
};
