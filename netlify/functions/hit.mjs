// Visitor counter: one row per visitor per day in docs (col "visits"). Only the owner can read them.
import { json, SB_URL } from "./_lib/common.mjs";
import { memLimit, clientIp } from "./_lib/security.mjs";

const clip = (s, n) => String(s || "").slice(0, n);
const BOT = /bot|crawl|spider|slurp|preview|headless|lighthouse|facebookexternalhit|embedly|curl|wget|python|monitor|GoogleOther|Google-InspectionTool|Google-Extended|Google-Read-Aloud|AdsBot|Mediapartners/i;

export default async (req, context) => {
  if (req.method !== "POST") return json(405, { error: "POST only" });
  const key = process.env.SUPABASE_SERVICE_ROLE_KEY_good || process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!key) return json(503, { error: "not set up" });
  const ua = req.headers.get("user-agent") || "";
  if (BOT.test(ua)) return json(200, { ok: true });
  // cheap per-instance cap (no database call): one address can't flood the visit counter
  if (!memLimit("hit:" + clientIp(req, context), 3000, 3600e3)) return json(200, { ok: true });
  let b;
  try { b = await req.json(); } catch (e) { return json(400, { error: "bad request" }); }
  const v = String(b.v || "");
  if (!/^[a-z0-9]{8,24}$/.test(v)) return json(400, { error: "bad id" });
  const now = new Date();
  const d = new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York" }).format(now); // YYYY-MM-DD
  const H = { apikey: key, "Content-Type": "application/json", ...(key.startsWith("eyJ") ? { Authorization: `Bearer ${key}` } : {}) };
  let ref = "";
  try { const h = new URL(String(b.r || "")).hostname.replace(/^www\./, ""); if (h && !/mnaprep\.com$/.test(h)) ref = h; } catch (e) {}
  const geo = (context && context.geo) || {};
  const data = {
    d, t: now.toISOString(),
    p: clip(b.p, 120), ref: clip(ref, 80), src: clip(b.src, 40).toLowerCase(), cmp: clip(b.cmp, 60).toLowerCase(),
    dev: /Mobi|Android|iPhone|iPad/i.test(ua) ? "Phone" : "Computer",
    cc: clip(geo.country && geo.country.code, 4), country: clip(geo.country && geo.country.name, 40),
    region: clip(geo.subdivision && geo.subdivision.name, 40), city: clip(geo.city, 40),
    first: /^\d{4}-\d{2}-\d{2}$/.test(b.f || "") ? b.f : d, acct: !!b.a,
    ua: clip(ua.replace(/\s+/g, " "), 160), // keep the browser string so the next traffic spike can be traced (Dec 12 bot burst had none)
    iab: b.iab === true, sw: Math.min(9999, Math.max(0, Math.round(+b.sw) || 0)), lang: clip(b.lang, 10).toLowerCase(),
  };
  const id = `${d}_${v}`, rowUrl = `${SB_URL}/rest/v1/docs`, q = `col=eq.visits&id=eq.${encodeURIComponent(id)}`;
  // Merge into today's row without losing anything: create the row if the page-view hasn't landed yet, and only
  // write if nobody else changed the row meanwhile (retry), so parallel event + time updates can't overwrite each other.
  // exact-once: every payload carries a nonce; a retry of one the server already applied is ignored (no double counting)
  const nonce = clip(b.n, 16).replace(/[^a-z0-9]/gi, "");
  const dup = (cur) => { if (!nonce) return false; const nn = cur.nn || []; if (nn.includes(nonce)) return true; nn.push(nonce); cur.nn = nn.slice(-30); return false; };
  const secs = (cur) => Math.max(0, Math.round((Date.now() - Date.parse(cur.t || now.toISOString())) / 1000));
  // extras that explain drop-off: the last place they were, JS errors they hit, how fast the page was
  const meta = (cur) => {
    if (b.w) { cur.last = clip(b.w, 80); cur.lastAt = secs(cur); }
    if (Array.isArray(b.err)) { const e = cur.err || []; for (const m of b.err.slice(0, 3)) { const c = clip(m, 140); if (e.length < 5 && !e.includes(c)) e.push(c); } cur.err = e; }
    if (b.perf && typeof b.perf === "object" && !cur.perf) { const pf = {}; for (const k of ["ttfb", "dcl", "load", "lcp"]) { const x = Math.round(+b.perf[k]); if (x > 0 && x < 120000) pf[k] = x; } if (Object.keys(pf).length) cur.perf = pf; }
    if (b.iab === true) cur.iab = true;
    if (b.vit && typeof b.vit === "object") { // Core Web Vitals sent when the page closes: keep the worst INP/CLS seen today, first FCP
      const vt = cur.vit || {};
      for (const [k, mx] of [["fcp", 60000], ["inp", 60000], ["cls", 10000]]) { const x = Math.round(+b.vit[k]); if (!(x >= 0 && x <= mx)) continue; if (k === "cls" && !(x > 0 || b.vit.fcp)) continue; vt[k] = k === "fcp" ? (vt.fcp || x) : Math.max(vt[k] || 0, x); }
      if (Object.keys(vt).length) cur.vit = vt;
    }
    if (!cur.sw && +b.sw > 0) cur.sw = Math.min(9999, Math.round(+b.sw));
    if (!cur.lang && b.lang) cur.lang = clip(b.lang, 10).toLowerCase();
    return cur;
  };
  async function mutate(fn) {
    for (let i = 0; i < 14; i++) {
      if (i) await new Promise((r) => setTimeout(r, 15 + Math.random() * 45)); // back off so parallel writers take turns
      const g = await fetch(`${rowUrl}?${q}&select=data,updated_at`, { headers: H });
      const rows = g.ok ? await g.json() : [];
      if (!rows[0]) {
        const mk = await fetch(rowUrl, { method: "POST", headers: { ...H, Prefer: "resolution=ignore-duplicates,return=minimal" }, body: JSON.stringify({ col: "visits", id, uid: null, data, updated_at: data.t }) });
        if (!mk.ok) return false;
        continue;
      }
      const next = fn(rows[0].data || {});
      if (next === null) return true; // nothing to change
      const last = i === 13; // only after many collisions: write without the guard so a guard mismatch can never drop data
      const url = `${rowUrl}?${q}${last || !rows[0].updated_at ? "" : "&updated_at=eq." + encodeURIComponent(rows[0].updated_at)}`;
      const pr = await fetch(url, { method: "PATCH", headers: { ...H, Prefer: "return=representation" }, body: JSON.stringify({ data: next, updated_at: new Date().toISOString() }) });
      if (pr.ok && (last || (await pr.json()).length)) return true;
    }
    return false;
  }
  if (b.ev && typeof b.ev === "object") { // funnel events: add counts to today's row (data.ev)
    const add = {}; let n = 0;
    for (const [k, c] of Object.entries(b.ev)) { const x = Math.round(+c || 0); if (/^[a-z0-9_]{2,40}$/.test(k) && x > 0 && x <= 50 && n < 40) { add[k] = x; n++; } }
    if (!n) return json(200, { ok: true });
    const ok = await mutate((cur) => { if (dup(cur)) return null; const evs = cur.ev || {}, ets = cur.ets || {}; for (const [k, c] of Object.entries(add)) { if (!evs[k]) ets[k] = secs(cur); evs[k] = Math.min(500, (evs[k] || 0) + c); } cur.ev = evs; cur.ets = ets; return meta(cur); });
    if (!ok) console.error("event write failed", id);
    return json(ok ? 200 : 502, ok ? { ok: true } : { error: "failed" });
  }
  if (b.time && typeof b.time === "object") { // time-spent update: add seconds to today's row
    const add = {}; let n = 0;
    for (const [k, s] of Object.entries(b.time)) { const sec = Math.round(+s || 0); if (sec > 0 && sec <= 3600 && n < 30) { add[clip(k, 80)] = sec; n++; } }
    if (!n) return json(200, { ok: true });
    const ok = await mutate((cur) => { if (dup(cur)) return null; const tm = cur.time || {}; for (const [k, s] of Object.entries(add)) tm[k] = Math.min(86400, (tm[k] || 0) + s); cur.time = tm; return meta(cur); });
    if (!ok) console.error("time write failed", id);
    return json(ok ? 200 : 502, ok ? { ok: true } : { error: "failed" });
  }
  if (b.vit && typeof b.vit === "object") { // vitals-only payload (page closing)
    const ok = await mutate((cur) => (dup(cur) ? null : meta(cur)));
    return json(ok ? 200 : 502, ok ? { ok: true } : { error: "failed" });
  }
  // page-view: create today's row, or (if an event got there first) fill in whatever it was missing, e.g. the source
  const ok = await mutate((cur) => {
    let ch = false;
    for (const k of ["p", "ref", "src", "cmp", "cc", "country", "region", "city"]) if (!cur[k] && data[k]) { cur[k] = data[k]; ch = true; }
    if (data.acct && !cur.acct) { cur.acct = true; ch = true; }
    for (const k of ["sw", "lang"]) if (!cur[k] && data[k]) { cur[k] = data[k]; ch = true; }
    if (data.iab && !cur.iab) { cur.iab = true; ch = true; }
    return ch ? cur : null;
  });
  if (!ok) { console.error("visit write failed", id); return json(502, { error: "failed" }); }
  return json(200, { ok: true });
};
