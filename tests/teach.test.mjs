import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
const rd = (p) => fs.readFileSync(new URL("../" + p, import.meta.url), "utf8");
const app = rd("js/app.js"), lessons = rd("js/lessons.js"), teach = rd("js/teach.js"), html = rd("index.html"), vl = rd("js/vlesson.js");

test("every track row folds and opens: a row click never leaves the Learn page", () => {
  assert.doesNotMatch(app, /details\.track > summary"\)\.forEach/);
  assert.match(app, /if\(!OPEN\.size&&!openSet\)/);
  assert.match(app, /class="tr-page" data-page=/);
});

test("the teaching layer is hooked into both question screens and loads after everything that wraps showBrief", () => {
  assert.match(app, /opts\.teach\?opts\.teach\.sure\(b,/);
  assert.match(app, /opts\.teach\.after\(\$\("#fb"\)/);
  assert.match(lessons, /opts\.teach \? opts\.teach\.sure\(b,/);
  assert.match(lessons, /opts\.teach\.after\(/);
  const at = html.indexOf("js/teach.js");
  assert.ok(at > 0);
  for (const f of fs.readdirSync(new URL("../js/", import.meta.url)).filter((f) => f !== "teach.js" && /window\.showBrief\s*=/.test(rd("js/" + f)))) assert.ok(html.indexOf("js/" + f) < at, f + " must load before teach.js");
});

test("spacing grows and there is no review queue", () => {
  const box = eval(app.match(/const BOX_DAYS=(\[[^\]]+\])/)[1]);
  assert.deepEqual(box, box.slice().sort((a, b) => a - b));
  assert.ok(box[0] === 1 && box.at(-1) >= 30);
  assert.doesNotMatch((teach + app).replace(/\/\*[\s\S]*?\*\//g, ""), /review queue/i);
});

test("a first-time student's first level stays plain", () => {
  assert.match(teach, /\|\| !anyCleared\(\)\) return prevBrief/);
  assert.match(teach, /S\.settings \|\| \{\}\)\.sure !== false && anyCleared\(\)/);
});

test("say-it-out-loud only uses questions that work without choices", () => {
  const open = eval("(" + teach.match(/function open_\(q\) (\{.*\})\n/)[0].replace("function open_", "function").trim() + ")");
  assert.ok(open(["What does ECM stand for?"]));
  assert.ok(open(["Why do bankers 'sanity-check' a DCF with comps?"]));
  for (const q of ["Which of these is a coverage group?", "What is the best answer?", "A bond is best described as:", "What of the following is true?"]) assert.ok(!open([q]), q);
});

test("every track has 10 lesson videos and a finish video, all on disk", () => {
  const m = JSON.parse(rd("data/lesson-videos.json"));
  const ids = vl.match(/TRACKS = \{([^}]+)\}/)[1].match(/\w+(?=:)/g);
  assert.deepEqual(ids.slice().sort(), Object.keys(m).sort());
  for (const id of ids) for (const k of [...Array(10).keys()].map((n) => String(n + 1)).concat("done")) assert.ok(fs.existsSync(new URL(".." + m[id][k], import.meta.url)), id + " " + k);
});
