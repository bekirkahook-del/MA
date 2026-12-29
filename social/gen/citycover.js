// THE NEW YORK COVER FOR THINGS THAT ARE NOT LIST POSTS (Bekir, Dec 28, 2026: "same backdrop for every single video", "put the new cover on the queued videos too").
//   node citycover.js video in.mp4 out.mp4 "YOUR MD MAKES 10X YOUR PAY" [seconds, default 1.4]
//       the video opens on our city with the title, slow push in, then cuts to the video. Drawn OVER the first seconds: same length, sound copied untouched, voice and captions stay in sync.
//       Schedule with videoCoverMilliseconds 500 so the title card is also the thumbnail.
//   node citycover.js ad ads.json OUTDIR
//       ads.json: [{key, head:["line","line"], sub:"text with <b>bold</b>", button:"FREE TO START"}] -> <key>-tt.jpg (1080x1920) and <key>-ig.jpg (1080x1350)
const fs = require("fs"), path = require("path"), os = require("os"), { spawnSync } = require("child_process");
const { chromium } = (() => { for (const m of ["playwright", "playwright-core"]) try { return require(m); } catch {} throw new Error("install playwright"); })();
const F = p => "data:font/woff2;base64," + fs.readFileSync(path.join(__dirname, "node_modules/@fontsource", p)).toString("base64");
const city = "data:image/jpeg;base64," + fs.readFileSync(path.join(__dirname, "city/nyc.jpg")).toString("base64");
const css = `@font-face{font-family:Plex;font-weight:400;src:url(${F("ibm-plex-sans/files/ibm-plex-sans-latin-400-normal.woff2")})}
@font-face{font-family:Plex;font-weight:600;src:url(${F("ibm-plex-sans/files/ibm-plex-sans-latin-600-normal.woff2")})}
@font-face{font-family:Arc;font-weight:900;src:url(${F("archivo/files/archivo-latin-900-normal.woff2")})}
@font-face{font-family:Arc;font-weight:800;src:url(${F("archivo/files/archivo-latin-800-normal.woff2")})}
*{margin:0;box-sizing:border-box}body{overflow:hidden;position:relative;background:#0a1428;color:#fff;font-family:Plex}
.ph{position:absolute;inset:0;background:url(${city}) center/cover}.sh{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,10,24,.42),rgba(4,10,24,.14) 42%,rgba(4,10,24,0) 58%,rgba(4,10,24,.2))}`;
// same label as the list covers (listpost.js), minus the swipe arrow
const card = t => `<html><head><style>${css}body{width:1080px;height:1920px}.ph{transform-origin:50% 62%}
.box{position:absolute;left:50px;right:50px;top:300px;text-align:center}
.lab{display:inline;background:#1F6B3F;font-family:Arc;font-weight:900;font-size:98px;line-height:1.36;padding:8px 28px;border-radius:20px;box-decoration-break:clone;-webkit-box-decoration-break:clone;text-transform:uppercase;letter-spacing:-1.5px;filter:drop-shadow(0 10px 26px rgba(0,0,0,.45))}</style></head>
<body><div class="ph"></div><div class="sh"></div><div class="box"><span class="lab">${t}</span></div></body></html>`;
const ad = (a, tall) => `<html><head><style>${css}body{width:1080px;height:${tall ? 1920 : 1350}px;text-align:center}.ph{background-position:center ${tall ? 50 : 20}%}
.top{position:absolute;left:40px;right:40px;top:${tall ? 196 : 62}px}.logo{font-family:Arc;font-weight:900;font-size:56px;letter-spacing:-1px;display:inline-flex;align-items:baseline;gap:12px;text-shadow:0 3px 16px rgba(0,0,0,.5)}.logo i{font-style:normal;color:#8FB0FF}.logo small{font:600 36px Plex}
h1{font-family:Arc;font-weight:800;font-size:${a.size || 118}px;line-height:1.02;letter-spacing:-4px;margin-top:${tall ? 34 : 22}px;text-shadow:0 8px 40px rgba(0,0,0,.6),0 2px 8px rgba(0,0,0,.45)}
p{font-size:44px;line-height:1.25;margin-top:26px;text-shadow:0 2px 14px rgba(0,0,0,.75),0 0 3px rgba(0,0,0,.5)}b{font-weight:600}
.bot{position:absolute;left:0;right:0;top:${tall ? 1310 : 1098}px}.btn{display:inline-grid;place-items:center;width:720px;height:112px;border-radius:18px;background:linear-gradient(90deg,#4C75FF,#2448DB);font-family:Arc;font-weight:800;font-size:46px;letter-spacing:.5px;box-shadow:0 14px 50px rgba(0,0,0,.6)}
.url{font-weight:600;font-size:38px;margin-top:26px}.url span{background:rgba(6,14,32,.78);padding:8px 24px;border-radius:14px}</style></head><body><div class="ph"></div><div class="sh"></div>
<div class="top"><div class="logo"><span>M<i>&amp;</i>A</span><small>Prep</small></div><h1>${a.head.join("<br>")}</h1><p>${a.sub}</p></div>
<div class="bot"><div class="btn">${a.button || "FREE TO START"}</div><div class="url"><span>mnaprep.com</span></div></div></body></html>`;
// nothing may run off the side, and the words must stop above the Empire State's lit crown
const check = (p, sel, floor) => p.evaluate(([sel, floor]) => [...document.querySelectorAll(sel)].filter(e => { const r = document.createRange(); r.selectNodeContents(e); const b = r.getBoundingClientRect(); return b.left < 24 || b.right > innerWidth - 24 || b.bottom > floor; }).map(e => e.textContent.trim()), [sel, floor]);
const die = m => { console.error(m); process.exit(2); };
(async () => {
  const [mode, a, b, title, secs] = process.argv.slice(2);
  if (!["video", "ad"].includes(mode) || !a || !b || (mode === "video" && !title)) die("usage: citycover.js video in.mp4 out.mp4 \"TITLE\" [seconds] | ad ads.json OUTDIR");
  const br = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  if (mode === "ad") { fs.mkdirSync(b, { recursive: true });
    for (const x of JSON.parse(fs.readFileSync(a, "utf8"))) for (const tall of [true, false]) {
      const p = await br.newPage({ viewport: { width: 1080, height: tall ? 1920 : 1350 } }); await p.setContent(ad(x, tall)); await p.evaluate(() => document.fonts.ready);
      const bad = await check(p, "h1,p", tall ? 900 : 660); if (bad.length) die(`TEXT DOES NOT FIT on ${x.key}: ${bad}`);
      await p.screenshot({ path: path.join(b, `${x.key}-${tall ? "tt" : "ig"}.jpg`), type: "jpeg", quality: 93 }); await p.close(); }
    await br.close(); return console.log("OK ads"); }
  if (title.split(/\s+/).length > 8) die("title: 8 words at most");
  const pr = JSON.parse(spawnSync("ffprobe", ["-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets", "-of", "json", a], { encoding: "utf8" }).stdout || "{}").streams?.[0];
  if (!pr || pr.width !== 1080 || pr.height !== 1920) die("need a 1080x1920 video");
  const [n1, n2] = pr.r_frame_rate.split("/").map(Number), fps = n1 / n2, N = Math.round((+secs || 1.4) * fps), dir = fs.mkdtempSync(path.join(os.tmpdir(), "citycover-"));
  const p = await br.newPage({ viewport: { width: 1080, height: 1920 } }); await p.setContent(card(title)); await p.evaluate(() => document.fonts.ready);
  const bad = await check(p, ".lab", 860); if (bad.length) die("TITLE DOES NOT FIT: " + bad);
  for (let i = 0; i < N; i++) { await p.evaluate(s => { document.querySelector(".ph").style.transform = `scale(${s})`; }, 1 + .07 * i / N); await p.screenshot({ path: path.join(dir, String(i).padStart(4, "0") + ".jpg"), type: "jpeg", quality: 96 }); }
  await br.close();
  const r = spawnSync("ffmpeg", ["-v", "error", "-y", "-i", a, "-framerate", pr.r_frame_rate, "-i", path.join(dir, "%04d.jpg"), "-filter_complex", "[1:v]format=yuv420p,setsar=1[c];[0:v][c]overlay=eof_action=pass:format=yuv420[v]", "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", b], { encoding: "utf8" });
  fs.rmSync(dir, { recursive: true, force: true }); if (r.status !== 0) die(r.stderr);
  const n = +JSON.parse(spawnSync("ffprobe", ["-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "json", b], { encoding: "utf8" }).stdout).streams[0].nb_read_packets;
  if (n !== +pr.nb_read_packets) die(`frame count changed: ${pr.nb_read_packets} -> ${n}`);
  console.log(`OK ${b}: ${N} cover frames, ${n} frames in all, sound copied`);
})();
