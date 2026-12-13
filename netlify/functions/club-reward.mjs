// Club Pro reward: start a club, get ONE other real person to join it, and both of you get 7 days of Pro (once per person, ever).
// POST { action, code, device, fp, fp2 } + Authorization: Bearer <token>
//   mine    (club owner)   - remembers the owner's device keys (salted hashes), then pays out if a joiner is already waiting
//   settle  (joiner)       - after Level 1, marks this member "ready", then pays out if the owner's keys are known
//
// Docs (server-only, uid null):
//   clubkeys/<ownerUid>     -> {k[]}                          hashed device keys of the club owner
//   clubjoin/<joinerUid>    -> {club, owner, st, k[], t}      st: "ready" | "paid" | "void"
//   clubown/<hashed key>    -> {uid}                          one account per device / inbox can ever count as a club joiner
//   clubreward/<uid>        -> {uid}                          first writer wins: one club reward per person, ever
//   clubguard/<...>         -> {n}                            site-wide and per-club brakes
//
// Anti-abuse (server-side, same spirit as refer.mjs):
//  1. Joiner needs a confirmed email, an account 10+ minutes old, Level 1 cleared, and a non-throwaway inbox.
//  2. Joiner must be an approved, not-banned member of the club, and not the owner. Different inbox (Gmail dots/+tags folded) than the owner.
//  3. Joiner's device / browser fingerprint / inbox must not match the owner's, and each can only ever count for one club.
//  4. Each person can collect this reward once, ever (clubreward). The owner is paid for the first qualifying joiner only.
//  5. Site-wide cap of 100 payouts a day; per-account rate limits. Every "no" answers the same way so the endpoint can't be probed.
import { json, getUser, getBilling, setBilling, getDoc, rebuildProList, SB_URL, hitLimit, tooMany, bump, clientIp, claimOwner, isConfirmed } from "./_lib/common.mjs";
import { svc } from "./_lib/mail.mjs";
import { H, canon, tempDomain, range } from "./_lib/identity.mjs";

const DAYS = 7, DAY = 864e5, MIN_AGE_MS = 10 * 60e3, GLOBAL_PER_DAY = 100;
const CODE_RE = /^[a-z0-9]{4,8}$/;
const UUIDRE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const SAME = () => json(200, { ok: true, drop: false, paid: false });

async function put(col, id, data) {
  const r = await fetch(`${SB_URL}/rest/v1/docs?on_conflict=col,id`, {
    method: "POST", headers: { ...svc(), Prefer: "resolution=merge-duplicates,return=minimal" },
    body: JSON.stringify({ col, id, uid: null, data, updated_at: new Date().toISOString() }),
  });
  if (!r.ok) throw new Error("save failed " + r.status);
}
const devKeys = (b, ip) => {
  const dev = String(b.device || "").slice(0, 80), f = String(b.fp || "").slice(0, 300), f2 = String(b.fp2 || "").slice(0, 120);
  if (dev.length < 16 || f.length < 10) return null;
  const keys = ["dev:" + H(dev), "ipfp:" + H(ip + "|" + f)];
  if (f2) keys.push("gpu:" + H(range(ip) + "|" + f2));
  return keys;
};
async function adminUser(uid) {
  if (!UUIDRE.test(uid || "")) return null;
  const r = await fetch(`${SB_URL}/auth/v1/admin/users/${uid}`, { headers: svc(), signal: AbortSignal.timeout(8000) }).catch(() => null);
  return r && r.ok ? await r.json() : null;
}
async function waiting(code) {
  const r = await fetch(`${SB_URL}/rest/v1/docs?col=eq.clubjoin&data-%3E%3Eclub=eq.${code}&data-%3E%3Est=eq.ready&select=id,data&limit=50`, { headers: svc(), signal: AbortSignal.timeout(8000) });
  if (!r.ok) throw new Error("read failed " + r.status);
  return await r.json();
}
// Gives `uid` one week of Pro, once per person ever. Returns true only if THIS call paid them.
async function payOnce(uid) {
  if (!(await claimOwner("clubreward", uid, crypto.randomUUID()))) return false; // a fresh token per call, so only the first writer ever wins
  const bill = (await getBilling(uid)) || {};
  await setBilling(uid, { ...bill, passUntil: Math.max(bill.passUntil || 0, Date.now()) + DAYS * DAY });
  return true;
}
// Looks for a waiting joiner who qualifies against the owner, and pays both. Safe to call any time, as often as you like.
async function settleClub(code, now) {
  const club = await getDoc("clubs", code);
  if (!club || club.gone || !club.owner) return { owner: false, joiner: false };
  const ok = await getDoc("clubkeys", club.owner);
  if (!ok || !(ok.k || []).length) return { owner: false, joiner: false }; // owner hasn't opened the club on this build yet
  const ownerUser = await adminUser(club.owner);
  if (!ownerUser || !isConfirmed(ownerUser) || tempDomain(ownerUser.email)) return { owner: false, joiner: false };
  const mine = new Set(ok.k);
  for (const row of await waiting(code)) {
    const j = row.data || {}, jid = row.id;
    if (jid === club.owner || !(club.members || {})[jid] || (club.ban || []).includes(jid) || (club.pending || []).includes(jid)) continue;
    if ((j.k || []).some(k => mine.has(k))) { await put("clubjoin", jid, { ...j, st: "void" }); continue; } // same device or network as the owner
    const ju = await adminUser(jid);
    if (!ju || !isConfirmed(ju) || canon(ju.email) === canon(ownerUser.email)) { await put("clubjoin", jid, { ...j, st: "void" }); continue; }
    if ((await bump("clubguard", `global:${Math.floor(now / DAY)}`, null, GLOBAL_PER_DAY)) === null) return { owner: false, joiner: false };
    await put("clubjoin", jid, { ...j, st: "paid", paid: now }); // flip first so a second request can't pay the same pair
    const joiner = await payOnce(jid), owner = await payOnce(club.owner);
    if (joiner || owner) await rebuildProList().catch(() => {});
    return { owner, joiner, joinerUid: jid };
  }
  return { owner: false, joiner: false };
}

export default async (req, context) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  const ip = clientIp(req, context);
  if (!(await hitLimit("clubrw-ip", ip, 40, 3600, false))) return tooMany();
  const user = await getUser(req);
  if (!user || !user.id) return json(401, { error: "Sign in first" });
  if (!(await hitLimit("clubrw", user.id, 40, 3600))) return tooMany();
  let b = {}; try { b = await req.json(); } catch (e) {}
  const code = String(b.code || "").toLowerCase(), now = Date.now();
  if (!CODE_RE.test(code)) return SAME();
  if (!isConfirmed(user)) return json(409, { error: "Confirm your email first", code: "unconfirmed" });
  if (tempDomain(user.email)) return SAME();
  const keys = devKeys(b, ip);
  if (!keys) return SAME();

  try {
    const club = await getDoc("clubs", code);
    if (!club || club.gone) return SAME();

    if (b.action === "mine") {
      if (club.owner !== user.id) return SAME();
      const prev = (await getDoc("clubkeys", user.id)) || { k: [] };
      await put("clubkeys", user.id, { k: [...new Set([...(prev.k || []), ...keys])].slice(-8) });
      const res = await settleClub(code, now);
      return json(200, { ok: true, drop: false, paid: !!res.owner, days: res.owner ? DAYS : 0, role: "owner" });
    }

    if (b.action === "settle") {
      if (club.owner === user.id || !(club.members || {})[user.id] || (club.ban || []).includes(user.id) || (club.pending || []).includes(user.id)) return SAME();
      const done = await getDoc("clubjoin", user.id);
      if (done && done.st === "paid") return json(200, { ok: true, drop: true, paid: false });
      if (done && done.st === "void") return json(200, { ok: true, drop: true, paid: false });
      if (now - Date.parse(user.created_at || 0) < MIN_AGE_MS) return json(409, { error: "Not yet", code: "not_yet" });
      const p = await getDoc("players", user.id).catch(() => null);
      if (!(p && +p.levels >= 1)) return json(409, { error: "Clear Level 1 first", code: "not_yet" });
      // one account per device / inbox can ever count as a club joiner
      for (const k of [...keys, "mail:" + H(canon(user.email))]) if (!(await claimOwner("clubown", k, user.id))) { await put("clubjoin", user.id, { club: code, owner: club.owner, st: "void", t: now }); return json(200, { ok: true, drop: true, paid: false }); }
      await put("clubjoin", user.id, { club: code, owner: club.owner, st: "ready", k: keys, t: now });
      let res = { owner: false, joiner: false }, me = false;
      for (let i = 0; i < 5 && !me; i++) { // pays waiting joiners one at a time until it reaches this one
        res = await settleClub(code, now);
        if (!res.joinerUid) break;
        me = res.joinerUid === user.id;
      }
      return json(200, { ok: true, drop: me, paid: me && res.joiner, days: me && res.joiner ? DAYS : 0, role: "member" });
    }
  } catch (e) { console.error("club reward", String(e)); return json(502, { error: "Try again in a minute" }); }
  return json(400, { error: "Unknown action" });
};
