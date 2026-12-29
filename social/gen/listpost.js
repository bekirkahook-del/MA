// LIST PHOTO POST: the format behind every TikTok of ours over 20,000 views (Sept 29 - Oct 17, 2026). Rules: social/godsquad/VIRAL.md
// Usage: node listpost.js spec.json OUTDIR
//   -> <key>-tt1.jpg (1080x1920 cover, TikTok), <key>-ig1.jpg (1080x1350 cover, Instagram + Facebook), <key>-2.jpg (1080x1350 list, all three)
// spec: {key, format:"list", hook:"BEST BIG TEN BUSINESS SCHOOLS", title:"...", subtitle:"...", source:"... https://...", sourceLine:"short text printed on the list",
//        layout:"table"|"grid", cols:["School","SAT",...], rows:[{rank:"T6", logo:"umich.edu", name:"Michigan", sub:"Ross", cells:["...","..."], hot?:true, badge?:["W","#4B2E83","#E8D3A2"]}],
//        caption:"plain line(s) + 3-5 hashtags, no link, no pitch"}
//        noLogo:true (no logo column), rankHead:"Step" (first column title), rowName/rowSub/rowLogo/bigSize (px, for short lists),
//        askedTop5:true (only when Bekir asks for a top 5), ownBrand:true + handle:"@mnaprep" (needed when M&A Prep is a row: the list is signed by us, TikTok commercialContentOwnBrand true)
// logo = gen/logos/<logo>.png, never AI-drawn. No logo -> typed badge.
// 4:5 list on purpose: TikTok centers it with bars above and below, so its caption and buttons never cover the numbers.
const fs = require("fs"), path = require("path");
const { chromium } = (() => { for (const m of ["playwright", "playwright-core"]) try { return require(m); } catch {} throw new Error("install playwright"); })();
const [, , specPath, outDir] = process.argv;
const py = ["python3", "python"].find(p => require("child_process").spawnSync(p, ["-c", "1"]).status === 0);
const g = require("child_process").spawnSync(py, [path.join(__dirname, "../studio/copygate.py"), "--list", specPath], { encoding: "utf8" });
process.stdout.write(g.stdout || ""); process.stderr.write(g.stderr || ""); if (g.status !== 0) process.exit(3);
const S = JSON.parse(fs.readFileSync(specPath, "utf8"));
const F = p => "data:font/woff2;base64," + fs.readFileSync(path.join(__dirname, "node_modules/@fontsource", p)).toString("base64");
const img = p => "data:image/png;base64," + fs.readFileSync(p).toString("base64");
const photo = img(path.join(__dirname, "jpm.png"));
const fonts = `@font-face{font-family:Plex;font-weight:600;src:url(${F("ibm-plex-sans/files/ibm-plex-sans-latin-600-normal.woff2")})}
@font-face{font-family:Arc;font-weight:900;src:url(${F("archivo/files/archivo-latin-900-normal.woff2")})}
@font-face{font-family:PF;font-weight:400;src:url(${F("playfair-display/files/playfair-display-latin-400-normal.woff2")})}
@font-face{font-family:PFB;font-weight:900;src:url(${F("playfair-display/files/playfair-display-latin-900-normal.woff2")})}
*{margin:0;box-sizing:border-box;font-variant-numeric:lining-nums tabular-nums}`;
const cover = (W, H) => `<html><head><style>${fonts}body{width:${W}px;height:${H}px;overflow:hidden;position:relative}
.ph{position:absolute;inset:0;background:url(${photo}) center/cover}.sh{position:absolute;inset:0;background:rgba(4,10,24,.45)}
.box{position:absolute;left:60px;right:60px;top:50%;transform:translateY(-50%);text-align:center}
.box span{display:inline;background:#2E5A3A;color:#fff;font-family:Plex;font-weight:600;font-size:${S.hookSize || 92}px;line-height:1.32;padding:6px 26px;border-radius:22px;box-decoration-break:clone;-webkit-box-decoration-break:clone;text-transform:uppercase;letter-spacing:-1px}
.arr{display:inline-block;margin-top:26px;background:#2E5A3A;color:#fff;font-family:Plex;font-size:70px;padding:0 40px 10px;border-radius:20px}</style></head><body>
<div class="ph"></div><div class="sh"></div><div class="box"><span>${S.hook}</span><br><div class="arr">—&gt;</div></div></body></html>`;
const H = 1350, n = S.rows.length;
const sheet = S => {
const mark = (r, px) => { if (S.noLogo) return ""; const f = r.logo && path.join(__dirname, "logos", r.logo + ".png");
  if (f && fs.existsSync(f)) return `<img src="${img(f)}" style="width:${px}px;height:${px}px">`;
  const [t, bg, fg] = r.badge || [r.name.replace(/[^A-Za-z ]/g, "").split(" ").map(w => w[0]).join("").slice(0, 3), "#1B2843", "#fff"];
  return `<i style="width:${px}px;height:${px}px;background:${bg};color:${fg};font-size:${Math.round(px * (t.length > 2 ? .36 : t.length > 1 ? .46 : .68))}px">${t}</i>`; };
const HEAD = S.headH || 236, FOOT = 74, n = S.rows.length, grid = S.layout === "grid";
const colsN = S.columns || 3, per = Math.ceil(n / colsN);
const css = `${fonts}body{width:1080px;height:${H}px;overflow:hidden;position:relative;background:#fff;color:#111;font-family:Plex}
.hd{height:${HEAD}px;position:relative;background:url(${photo}) center 30%/cover;color:#fff;display:flex;flex-direction:column;justify-content:center;padding:0 40px}
.hd:before{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,16,38,.95),rgba(6,16,38,.74))}.hd>*{position:relative}
h1{font-family:PFB;font-weight:900;font-size:${S.titleSize || 74}px;line-height:1.02;letter-spacing:-1.5px}h1 em{font-style:normal;color:#E8C368}
h2{font-family:Plex;font-weight:600;font-size:27px;margin-top:12px;color:#DCE4F2}
img{object-fit:contain;flex:none;border-radius:6px}i{font-style:normal;display:grid;place-items:center;border-radius:8px;font-family:Arc;font-weight:900;flex:none}
.ft{position:absolute;left:0;right:0;bottom:0;height:${FOOT}px;padding:0 30px;display:flex;align-items:center;justify-content:space-between;gap:24px;font-size:18px;line-height:1.25;color:#39435a;border-top:2px solid #0E1B36;background:#fff}.ft b{color:#0E1B36;font-size:20px;white-space:nowrap}`;
const rowH = Math.floor((H - HEAD - FOOT - (grid ? 12 : 52)) / (grid ? per : n));
const body = grid ? `<style>.g{display:grid;grid-template-columns:repeat(${colsN},1fr);padding:6px 14px;gap:0 12px}.c{height:${rowH}px;display:flex;align-items:center;gap:9px;border-bottom:1px solid #D8DDE8;overflow:hidden;white-space:nowrap}
.c .k{width:50px;text-align:right;font-family:Arc;font-weight:900;font-size:23px;color:#A97812}.c .n{font-size:${S.nameSize || 25}px;line-height:1.02;color:#0E1B36}.c .n small{display:block;font-size:16px;color:#6A748A;margin-top:3px}.c.hot{background:#FBF3DC}</style>
<div class="g">${Array.from({ length: colsN }, (_, c) => `<div>${S.rows.slice(c * per, c * per + per).map(r => `<div class="c${r.hot ? " hot" : ""}"><div class="k">${r.rank}</div>${mark(r, Math.min(42, rowH - 10))}<div class="n">${r.name}${r.sub ? `<small>${r.sub}</small>` : ""}</div></div>`).join("")}</div>`).join("")}</div>`
  : `<style>table{width:100%;border-collapse:collapse}th{background:#0E1B36;color:#fff;font-size:22px;height:52px;text-align:left;padding:0 12px;font-weight:600}th:first-child,td:first-child{text-align:center;width:96px}
td{height:${rowH}px;border-bottom:1px solid #D8DDE8;padding:0 12px;font-size:${S.cellSize || 26}px;color:#1d2740;line-height:1.12}td.k{font-family:Arc;font-weight:900;font-size:32px;color:#A97812}.s{display:flex;align-items:center;gap:14px}.s b{font-size:${S.rowName || 29}px;color:#0E1B36;line-height:1.05}.s small{display:block;font-size:${S.rowSub || 19}px;color:#6A748A;font-weight:600}
tr:nth-child(even) td{background:#F6F8FC}tr.hot td{background:#FBF3DC}td.big{font-family:Arc;font-weight:900;color:#0E1B36;font-size:${S.bigSize || S.cellSize || 26}px}</style>
<table><thead><tr><th>${S.rankHead || "Rank"}</th>${S.cols.map(c => `<th>${c}</th>`).join("")}</tr></thead><tbody>${S.rows.map((r, i) => `<tr class="${r.hot ? "hot" : ""}"><td class="k">${r.rank ?? i + 1}</td><td><div class="s">${mark(r, Math.min(S.rowLogo || 56, rowH - 12))}<div><b>${r.name}</b>${r.sub ? `<small>${r.sub}</small>` : ""}</div></div></td>${r.cells.map((c, j) => `<td class="${j === (S.bigCol ?? -1) ? "big" : ""}">${c}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
return `<html><head><style>${css}</style></head><body><div class="hd"><h1>${S.title}</h1><h2>${S.subtitle}</h2></div>${body}<div class="ft"><span>${S.sourceLine}</span><b>${S.handle || "@bluechipfinancial"}</b></div></body></html>`; };
// layout "radar": one octagon per row. cells = the real numbers, place = its rank on each axis (1 = edge). TikTok gets one school a slide, IG/FB get 4 a slide (IG takes 10 slides at most).
const nOf = S.rows.length;
const logoOf = (r, px) => `<img src="${img(path.join(__dirname, "logos", r.logo + ".png"))}" style="width:${px}px;height:${px}px;object-fit:contain;flex:none">`;
const octagon = (r, W, Hh, R, f) => { const cx = W / 2, cy = Hh / 2, k = S.axes.length, at = (i, d) => { const a = -Math.PI / 2 + i * 2 * Math.PI / k; return [cx + d * Math.cos(a), cy + d * Math.sin(a)]; };
  const poly = d => S.axes.map((_, i) => at(i, typeof d === "number" ? d : d(i)).map(v => v.toFixed(1)).join(",")).join(" "), far = i => R * (nOf + 1 - r.place[i]) / nOf;
  return `<svg width="${W}" height="${Hh}" viewBox="0 0 ${W} ${Hh}">${[1, .75, .5, .25].map(q => `<polygon points="${poly(R * q)}" fill="${q === 1 ? "#F6F8FC" : "none"}" stroke="${q === 1 ? "#9AA5BC" : "#D8DDE8"}" stroke-width="${q === 1 ? 2 : 1}"/>`).join("")}${S.axes.map((_, i) => { const [x, y] = at(i, R); return `<line x1="${cx}" y1="${cy}" x2="${x}" y2="${y}" stroke="#D8DDE8"/>`; }).join("")}
<polygon points="${poly(far)}" fill="#2E7D4F" fill-opacity=".32" stroke="#2E7D4F" stroke-width="${f.line}" stroke-linejoin="round"/>${S.axes.map((_, i) => { const [x, y] = at(i, far(i)); return `<circle cx="${x}" cy="${y}" r="${f.dot}" fill="#2E7D4F" stroke="#fff" stroke-width="2"/>`; }).join("")}
${S.axes.map((n, i) => { const [x, y] = at(i, R + f.gap), c = Math.cos(-Math.PI / 2 + i * 2 * Math.PI / k), an = c > .2 ? "start" : c < -.2 ? "end" : "middle", up = i === 0 ? -f.val * .95 : i === k / 2 ? f.name : 0;
    return `<g text-anchor="${an}" font-family="Plex" font-weight="600"><text class="t" x="${x}" y="${y + up}" font-size="${f.name}" fill="#4A556E">${n}</text><text class="t" x="${x}" y="${y + up + f.val}" font-size="${f.val}" font-family="Arc" font-weight="900" fill="#0E1B36">${r.cells[i]}<tspan font-family="Plex" font-weight="600" font-size="${f.name}" fill="#8A6210"> #${r.place[i]}</tspan></text></g>`; }).join("")}</svg>`; };
const base = `${fonts}body{width:1080px;height:1350px;overflow:hidden;position:relative;background:#fff;color:#0E1B36;font-family:Plex}
.ft{position:absolute;left:0;right:0;bottom:0;height:92px;padding:0 30px;display:flex;align-items:center;justify-content:space-between;gap:24px;font-size:18px;line-height:1.25;color:#39435a;border-top:2px solid #0E1B36;background:#fff}.ft b{color:#0E1B36;font-size:20px;white-space:nowrap}`;
const foot = `<div class="ft"><span>${S.sourceLine}</span><b>${S.handle || "@bluechipfinancial"}</b></div>`;
const one = r => `<html><head><style>${base}.hd{height:210px;position:relative;background:url(${photo}) center 30%/cover;color:#fff;display:flex;align-items:center;gap:30px;padding:0 44px}.hd:before{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,16,38,.95),rgba(6,16,38,.74))}.hd>*{position:relative}
.hd i{font-style:normal;font-family:Arc;font-weight:900;font-size:110px;color:#E8C368}.hd span{background:#fff;border-radius:18px;padding:12px;display:flex}h1{font-family:PFB;font-weight:900;font-size:76px;line-height:1}</style></head><body><div class="hd"><i>#${r.rank}</i><span>${logoOf(r, 104)}</span><h1>${r.name}</h1></div>${octagon(r, 1080, 1040, 300, { name: 28, val: 44, gap: 34, line: 5, dot: 9 })}${foot}</body></html>`;
const four = rs => `<html><head><style>${base}.g{display:grid;grid-template-columns:1fr 1fr;height:1258px;grid-template-rows:1fr 1fr}.q{border:1px solid #D8DDE8;overflow:hidden}.q h2{display:flex;align-items:center;gap:12px;height:76px;padding:0 18px;font-family:PFB;font-weight:900;font-size:36px;background:#0E1B36;color:#fff}.q h2 i{font-style:normal;font-family:Arc;font-size:40px;color:#E8C368}.q h2 span{background:#fff;border-radius:8px;padding:4px;display:flex}
.how{grid-column:span 1;padding:40px 36px;font-size:32px;line-height:1.35;background:#F6F8FC}.how b{display:block;font-family:PFB;font-size:46px;margin-bottom:18px}</style></head><body><div class="g">${rs.map(r => r.how ? `<div class="q how"><b>${r.how}</b>${r.text}</div>` : `<div class="q"><h2><i>#${r.rank}</i><span>${logoOf(r, 42)}</span>${r.name}</h2>${octagon(r, 538, 548, 128, { name: 19, val: 27, gap: 16, line: 3, dot: 5 })}</div>`).join("")}</div>${foot}</body></html>`;
const HOW = [{ how: "How to read it", text: "Each point is one real number. The closer to the edge, the better that school does against the other 24." }, { how: "The # sign", text: "Its place among our top 25 on that number. #1 touches the edge." }, { how: "The order", text: "4 million formulas ranked the schools on 22 numbers. These are 8 of them." }];
const deck = () => { const g = []; for (let i = 0; i < nOf; i += 4) g.push(S.rows.slice(i, i + 4)); const L = g[g.length - 1]; while (L.length < 4) L.push(HOW[L.length - 1]);
  return [...S.rows.map((r, i) => [`t${String(i + 1).padStart(2, "0")}`, one(r), 1080, 1350]), ...g.map((q, i) => [`g${i + 1}`, four(q), 1080, 1350])]; };
(async () => { fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch(process.env.CHROME ? { executablePath: process.env.CHROME } : {});
  const jobs = [["tt1", cover(1080, 1920), 1080, 1920], ["ig1", cover(1080, 1350), 1080, 1350], ...(S.layout === "radar" ? deck() : [["2", sheet(S), 1080, H], ...(S.why ? [["3", sheet({ handle: S.handle, ...S.why }), 1080, H]] : [])])];
  await Promise.all([0, 1, 2, 3].map(async () => { for (let j; (j = jobs.shift());) { const [name, html, w, h] = j;
    const p = await b.newPage({ viewport: { width: w, height: h } }); await p.setContent(html); await p.waitForTimeout(250);
    const bad = await p.evaluate(() => { const o = []; const ft = document.querySelector(".ft"), F = ft ? ft.getBoundingClientRect().top : innerHeight;
      document.querySelectorAll(".n,td,.box,h1,h2").forEach(e => { const r = e.getBoundingClientRect(), c = e.closest(".c"), R = c ? c.getBoundingClientRect().right + 1 : innerWidth;
        if (r.right > R || r.bottom > F + 1 || (!e.closest(".hd") && !e.closest(".box") && e.scrollWidth > e.clientWidth + 2)) o.push(e.textContent.trim().slice(0, 40)); }); document.querySelectorAll("svg").forEach(s => { const b = s.getBoundingClientRect(); s.querySelectorAll(".t").forEach(e => { const r = e.getBoundingClientRect(); if (r.left < b.left || r.right > b.right || r.top < b.top || r.bottom > b.bottom) o.push(e.textContent); }); }); return o; });
    if (bad.length) { console.error(`TEXT CUT OFF on ${name}:`, bad.slice(0, 8)); process.exitCode = 2; }
    await p.screenshot({ path: path.join(outDir, `${S.key}-${name}.jpg`), type: "jpeg", quality: 93 }); await p.close(); } }));
  await b.close(); console.log("OK", S.key, `${n} rows`); })();
