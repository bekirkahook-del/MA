// Slide 1 of every carousel must score 5/5 in social/studio/copygate.py (slide1_score), or the makers stop. Ranked lists have their own 5 points:
// Bekir's approved ALL CAPS covers (top 50, countdown, pay maps) are never asked to become questions.
import { test } from "node:test"; import assert from "node:assert/strict"; import { spawnSync } from "node:child_process"; import fs from "node:fs"; import os from "node:os"; import path from "node:path"; import { fileURLToPath } from "node:url";
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), ".."), PY = ["python3", "python"].find(p => spawnSync(p, ["-c", "1"]).status === 0);
const GATE = path.join(R, "social/studio/copygate.py"), py = code => { const r = spawnSync(PY, ["-c", `import sys,json\nsys.path[:0]=[r'${R}/social/gen',r'${R}/social/studio']\n${code}`], { encoding: "utf8" }); assert.equal(r.status, 0, r.stderr); return JSON.parse(r.stdout); };
const tmp = o => { const f = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "s1-")), "s.json"); fs.writeFileSync(f, JSON.stringify(o)); return f; };
const maker = (js, spec) => spawnSync(process.execPath, [path.join(R, "social/gen", js), tmp(spec), os.tmpdir()], { encoding: "utf8" });

test("every list in mklists.py, the old winners included, is 5/5 and passes the list gate", () => {
  const x = py("import mklists as m,copygate as c\nprint(json.dumps({k:[c.slide1_score(d['hook'],d)[0],c.list_gate(d)[0]] for k,d in m.LISTS.items()}))");
  assert.ok(x["list-top50"] && x["school-01"] && x["list-finmap"]);
  for (const [k, v] of Object.entries(x)) assert.deepEqual(v, [5, true], k);
});
test("every list spec already made still passes", () => {
  const L = path.join(R, "social/list"); let n = 0;
  for (const d of fs.readdirSync(L)) if (fs.statSync(path.join(L, d)).isDirectory()) for (const f of fs.readdirSync(path.join(L, d)).filter(f => /^(list|school)-.*\.json$/.test(f))) { n++; assert.equal(spawnSync(PY, [GATE, "--list", path.join(L, d, f)]).status, 0, `${d}/${f}`); }
  assert.ok(n > 40, `only ${n}`);
});
test("a question hook is 5/5, a flat one is not", () => {
  const s = py(`import copygate as c\nprint(json.dumps([c.slide1_score(h)[0] for h in ["Is your resume too long?","Want your resume to look like this?","Your resume is 2 pages long.","TOP 50 BUSINESS SCHOOLS",""]]))`);
  assert.deepEqual(s.slice(0, 2), [5, 5]); for (const v of s.slice(2)) assert.ok(v < 5);
});
test("list covers lose points for lower case, 9+ words, no ranking word, a slow opener or a pitch", () => {
  const s = py(`import copygate as c\nprint(json.dumps([c.slide1_score(h,{'format':'list'})[0] for h in ["Best Business Schools","THE BEST BUSINESS SCHOOLS IN ALL OF THE COUNTRY","BUSINESS SCHOOLS","TODAY THE BEST SCHOOLS","BEST PREP IS MNAPREP"]]))`);
  assert.deepEqual(s, [4, 4, 4, 4, 4]);
});
test("the makers stop with exit 3 before drawing", () => {
  const list = JSON.parse(fs.readFileSync(path.join(R, "social/list/2027-01-14/list-finmajors.json"), "utf8"));
  assert.equal(maker("listpost.js", { ...list, hook: "FINANCE MAJORS BY SCHOOL" }).status, 3);
  assert.equal(maker("render.js", { date: "_t", decks: { a: { slides: ["<h1>Your resume is 2 pages long.</h1>", "<h2>x</h2>"] } } }).status, 3);
  assert.equal(maker("tabledeck.js", { key: "a", hook: "BEST SCHOOLS", rows: [] }).status, 3);
  const r = spawnSync(PY, ["-c", `import sys,runpy,json\nsys.path.insert(0,r'${R}/social/studio')\nimport copygate\ncopygate.list_gate=lambda d:(False,['test'])\nsys.argv=['mklists.py','list-top50','_slide1test']\nrunpy.run_path(r'${R}/social/gen/mklists.py',run_name='__main__')`], { encoding: "utf8" });
  assert.equal(r.status, 3, r.stderr); assert.ok(!fs.existsSync(path.join(R, "social/list/_slide1test")), "no spec is written on a fail");
});
test("most finance majors: the slide matches the federal counts, national places 1 to 20, no gaps", () => {
  const d = py("import mklists as m\nprint(json.dumps(m.LISTS['list-finmajors']))"), S = Object.values(JSON.parse(fs.readFileSync(path.join(R, "guides/_src/degrees.json"), "utf8")).schools);
  assert.equal(d.rows.length, 20);
  d.rows.forEach((r, i) => { const x = S.find(s => s.fin_rk === i + 1); assert.equal(r.rank, i + 1); assert.equal(+r.cells[0].replace(",", ""), x.fin); assert.equal(r.cells[1], Math.round(100 * x.fin / x.all) + "%"); assert.ok(fs.existsSync(path.join(R, "social/gen/logos", r.logo + ".png")), r.name); });
  assert.equal(d.rows[0].name, "Ohio State"); assert.equal(d.rows[1].name, "Baruch");
});
