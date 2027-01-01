// First visit (Bekir, Jan 1, 2027): sign-up wall -> skip as guest -> Home -> pushed to Learn. Never auto-opened into a lesson.
import test from "node:test"; import assert from "node:assert/strict"; import fs from "node:fs"; import vm from "node:vm"; import http from "node:http"; import path from "node:path"; import { createRequire } from "node:module";
const root = new URL("..", import.meta.url).pathname, rd = f => fs.readFileSync(path.join(root, f), "utf8");
const head = rd("index.html").match(/<script>\/\* First visit wall[\s\S]*?<\/script>/)[0].replace(/<\/?script>/g, "");
const wall = (url, ls = {}) => { const u = new URL(url, "https://mnaprep.com"), window = {};
  vm.runInNewContext(head, { window, setTimeout() {}, localStorage: { getItem: k => ls[k] ?? null }, location: { pathname: u.pathname, search: u.search, hash: u.hash }, document: { documentElement: { classList: { add() {}, remove() {} } } } }); return !!window.MA_WALL; };
test("who sees the wall", () => {
  for (const u of ["/", "/#home", "/?utm_source=video&utm_campaign=play", "/?utm_source=instagram&utm_campaign=bio", "/?plan=Ohio%20State", "/?ref=abcd"]) assert.ok(wall(u), u);
  for (const u of ["/#stats", "/#learn", "/?signup=1", "/?promo=x&auth=up", "/?mock=1", "/?ch=f-1", "/?code=1", "/#access_token=1"]) assert.ok(!wall(u), u);
  assert.ok(wall("/", { "ma-guest": "1" }), "people the old site let in without asking see it once");
  assert.ok(!wall("/", { "ma-wall": "1" })); assert.ok(!wall("/", { "sb-nbakxpnhcfzdosbzbupd-auth-token": "{}" }));
});
test("/play no longer asks for an auto-opened Level 1", () => assert.ok(!/l1=1/.test(rd("netlify.toml"))));

let pw = null; for (const from of [import.meta.url, "/opt/node22/lib/node_modules/x.js"]) { try { pw = createRequire(from)("playwright"); break; } catch (e) {} }
test("the real flow in a browser", { skip: !pw && "playwright not installed" }, async t => {
  const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split("?")[0]).replace(/\/$/, "/index.html"));
    if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { "content-type": { ".html": "text/html", ".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml" }[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r); });
  await new Promise(r => srv.listen(0, "127.0.0.1", r)); const base = `http://127.0.0.1:${srv.address().port}`, b = await pw.chromium.launch();
  const phone = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148 ";
  const open = async (url, ua, size) => { const c = await b.newContext({ viewport: size, ...(ua ? { userAgent: ua } : {}) }); await c.route("**/*", r => r.request().url().startsWith(base) ? r.continue() : r.abort());
    const p = await c.newPage(); p.errs = []; p.on("pageerror", e => p.errs.push(e.message)); await p.goto(base + url); return p; };
  const view = p => p.evaluate(() => document.querySelector(".view:not([hidden])").dataset.view), P = { width: 375, height: 600 };
  try {
    await Promise.all([["desktop", "/", null, { width: 1280, height: 800 }], ["phone", "/?utm_source=video&utm_campaign=play", phone + "Safari", P], ["Instagram", "/?utm_source=instagram&utm_campaign=bio", phone + "Instagram 350", P], ["TikTok", "/", phone + "musical_ly BytedanceWebview", P]].map(async ([n, url, ua, size]) => {
      const p = await open(url, ua, size), skip = p.locator("#mwSkip"); await skip.waitFor();
      await p.waitForTimeout(3500); // longer than any auto-open used to take
      assert.ok(await p.evaluate(() => { const r = document.querySelector("#mwSkip").getBoundingClientRect(), e = document.elementFromPoint(r.x + r.width / 2, r.y + r.height / 2); return e && e.id === "mwSkip"; }), n + ": skip is on screen and not covered");
      assert.equal(await p.locator(".ma-cn").count(), 0, n + ": no privacy bar on top of the wall"); assert.ok(await p.locator("#mwNote").isVisible(), n + ": the wall carries the privacy notice");
      assert.equal(await p.locator("#mwGg").count(), /Instagram|TikTok/.test(n) ? 0 : 1, n);
      await skip.click(); await p.locator(".nx").waitFor(); assert.equal(await view(p), "home", n);
      assert.ok(await p.locator("#overlay").isHidden(), n + ": no lesson opened"); assert.equal(await p.locator(".ma-cn").count(), 0, n + ": still no bar");
      await p.locator('.nx [data-n="learn"]').click(); await p.waitForTimeout(600); assert.equal(await view(p), "learn", n);
      await p.goto(base + "/"); await p.waitForTimeout(2500); assert.equal(await p.locator("#mkPlan:not([hidden]),.nx").count(), 0, n + ": neither comes back"); assert.equal(await view(p), "home");
      assert.deepEqual(p.errs, [], n); await p.context().close(); }));
    const p = await open("/", phone + "Safari", P); await p.locator("#mwSkip").click(); await p.locator(".nx").waitFor(); await p.keyboard.press("Escape");
    assert.equal(await p.locator(".nx").count(), 0); assert.equal(await view(p), "home"); assert.equal(await p.locator(".tab.nx-here").count(), 1); assert.ok(await p.locator("#landGo").isVisible());
    await p.locator('.tab[data-tab="learn"]').click(); assert.equal(await p.locator(".tab.nx-here").count(), 0);
    const s = await open("/?plan=Ohio%20State", phone + "Safari", P); await s.locator("#mwSkip").click(); await s.waitForTimeout(1500);
    assert.match(await s.locator("#spSch").inputValue(), /Ohio State/); assert.equal(await s.locator(".nx").count(), 0); assert.ok(await s.locator(".sp-card").evaluate(e => Math.abs(e.getBoundingClientRect().top) < 300));
  } finally { await b.close(); srv.close(); }
});
