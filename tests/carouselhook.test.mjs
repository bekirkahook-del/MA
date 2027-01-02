// Carousel hook gate (Bekir, Dec 22, 2026): "They just say your resume is 2 pages long. Instead ... is your resume too long?"
// social/studio/copygate.py carousel_hook: slide 1 + caption line 1 = question / conflict / curiosity aimed at the viewer, <= 10 words.
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

// Windows has no real python3 (it opens the Store), so use whichever one runs.
const PY = ["python3", "python"].find(p => spawnSync(p, ["-c", "1"]).status === 0) || "python3";
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const GATE = path.join(ROOT, "social/studio/copygate.py");
const hook = t => spawnSync(PY, [GATE, "--hook", t], { encoding: "utf8" }).status === 0;

test("Bekir's good hooks pass", () => {
  for (const h of ["Is your resume too long?", "Has someone criticized your resume?", "Is your resume not good enough?",
    "Want your resume to look like this?", "Is your resume killing your JPMorgan shot?", "Does your resume have these red flags?",
    'Do you freeze at "Why investment banking?" 3 fixes inside. 😬', "Still using your mouse in Excel? 3 keys beat it.",
    "Stop building models with your mouse", "What is this company worth?"]) assert.ok(hook(h), h);
});

test("flat statements, slow openers and long hooks fail", () => {
  for (const h of ["Your resume is 2 pages long.", "Your IB resume is two pages long. 👀", "You build models with your mouse. 🖱️",
    'You freeze at "Why investment banking?" 😬', "Business schools where grads earn the most", "Top 10 finance schools 2026",
    "Today we look at resumes?", "Here is a very long question that goes on and on about your resume?", ""]) assert.ok(!hook(h), h);
});

test("--carousel checks slide 1 HTML and caption line 1 of a render.js spec", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "hook-")), f = path.join(dir, "s.json");
  const deck = (s1, caption) => ({ date: "_t", decks: { a: { slides: [s1, "<h2>x</h2>"], caption } } });
  const run = spec => { fs.writeFileSync(f, JSON.stringify(spec)); return spawnSync(PY, [GATE, "--carousel", f], { encoding: "utf8" }).status; };
  assert.equal(run(deck('<div class="kicker">Resume</div><h1>Is your resume <em>too long?</em></h1>', "Is your resume too long? 👀\nmore")), 0);
  assert.equal(run(deck('<div class="kicker">Resume</div><h1>Your resume is <em>2 pages long.</em></h1>')), 1);
  assert.equal(run(deck("<h1>Is your resume too long?</h1>", "Your resume is 2 pages long.\nmore")), 1);
});

test("copygate posts with format carousel fail on a flat caption line 1", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "hook-")), f = path.join(dir, "p.json");
  const post = (text, slide1) => ({ platform: "tiktok", format: "carousel", slide1, text: text + "\nmnaprep.com (link in bio)" });
  fs.writeFileSync(f, JSON.stringify(post("Your IB resume is two pages long. 👀", "Your IB resume is two pages long.")));
  assert.equal(spawnSync(PY, [GATE, f], { encoding: "utf8" }).status, 1);
  fs.writeFileSync(f, JSON.stringify(post("Is your resume 2 pages long? Fix it tonight. 👀", "Is your resume too long?")));
  assert.equal(spawnSync(PY, [GATE, f], { encoding: "utf8" }).status, 0);
});

test("resume templates build and pass the gate (fictional person labeled)", () => {
  const date = "_hooktest"; const out = path.join(ROOT, "social", date);
  try {
    for (const k of ["mock", "flags"]) {
      const r = spawnSync(PY, [path.join(ROOT, "social/gen/resumedeck.py"), k, date], { encoding: "utf8" });
      assert.equal(r.status, 0, r.stdout + r.stderr);
      const spec = JSON.parse(fs.readFileSync(r.stdout.trim(), "utf8"));
      const d = Object.values(spec.decks)[0];
      assert.ok(/fictional/i.test(d.slides.join(" ")), "says fictional");
      assert.equal(spawnSync(PY, [GATE, "--carousel", r.stdout.trim()], { encoding: "utf8" }).status, 0);
    }
  } finally { fs.rmSync(out, { recursive: true, force: true }); }
});
