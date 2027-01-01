// /schools/ = the page TikTok school-list viewers land on (Jan 1, 2027). Numbers must match the data files; the countdown must not leak.
import test from "node:test"; import assert from "node:assert/strict"; import fs from "node:fs"; import vm from "node:vm";
const rd = f => fs.readFileSync(new URL("../" + f, import.meta.url), "utf8");
const page = rd("schools/index.html"), D = JSON.parse(page.match(/type="application\/json">(.*?)<\/script>/s)[1]);
const csv = f => { const [h, ...r] = rd("social/rankings/data/" + f).trim().split(/\r?\n/); const k = h.split(","); return r.map(l => { const c = l.match(/("([^"]|"")*"|[^,]*)(,|$)/g).map(x => x.replace(/,$/, "").replace(/^"|"$/g, "")); return Object.fromEntries(k.map((n, i) => [n, c[i]])); }); };
test("Top 50 and conference ranks and pay match the csv files", () => {
  const top = D.filter(s => s.top).sort((a, b) => a.top - b.top), want = csv("ourtop50.csv").slice(0, 50);
  assert.equal(top.length, 50);
  want.forEach((w, i) => { assert.equal(top[i].top, +w.rank); assert.equal(top[i].p1, +w.pay_1yr, w.name); });
  for (const w of csv("confpay.csv")) { const s = D.filter(x => x.c === w.conference && x.cr === +w.rank); assert.equal(s.length, 1, w.name); assert.equal(s[0].p1, +w.pay_1yr, w.name); }
});
test("every school names whose pay it is, and the page says where it comes from", () => {
  for (const s of D) { assert.match(s.b, / majors$/); assert.ok(s.p1 || s.p5, s.n); }
  assert.match(page, /College Scorecard/); assert.match(page, /federal student aid/);
});
test("kept out of Google and clear of the countdown list", () => {
  assert.match(page, /noindex,follow/); assert.ok(!rd("sitemap.xml").includes("/schools/"));
  const code = rd("tools/schools_build.py").replace(/""".*?"""/s, ""); assert.ok(!code.includes("millions"));
});
const head = rd("index.html").match(/<script>\/\* Jan 1, 2027: TikTok[\s\S]*?<\/script>/)[0].replace(/<\/?script>/g, "");
const land = (ua, url, ls = {}) => { const u = new URL(url, "https://mnaprep.com"); let to = null; const m = { ...ls };
  vm.runInNewContext(head, { navigator: { userAgent: ua }, localStorage: { getItem: k => m[k] ?? null, setItem: (k, v) => { m[k] = v; } }, location: { pathname: u.pathname, search: u.search, hash: u.hash, replace: x => { to = x; } } }); return [to, m]; };
const TT = "Mozilla/5.0 (iPhone) BytedanceWebview musical_ly_37";
test("a new TikTok visitor on the plain home page goes to /schools/ once; everyone else stays", () => {
  const [to, m] = land(TT, "/"); assert.equal(to, "/schools/?utm_source=tiktok&utm_campaign=bio"); assert.equal(land(TT, "/", m)[0], null);
  for (const u of ["/?l1=1", "/?plan=Ohio%20State", "/?ref=abcd", "/?signup=1", "/#stats", "/guides/"]) assert.equal(land(TT, u)[0], null, u);
  assert.equal(land("Mozilla/5.0 (iPhone) Safari", "/")[0], null); assert.equal(land("Mozilla/5.0 Instagram 300", "/")[0], null);
  assert.equal(land(TT, "/", { "ma-vfirst": "2026-12-01" })[0], null);
});
test("Level 1 never opens on top of the plan they asked for", () => {
  const src = rd("js/iabstart.js"); assert.ok(src.indexOf("MA_PLAN_PARAM") > 0 && src.indexOf("MA_PLAN_PARAM") < src.indexOf('setItem("ma-iab-l1"'));
  assert.match(rd("js/schoolplan.js"), /window\.MA_PLAN_PARAM=/);
});
