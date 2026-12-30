// Dec 29, 2026 (Bekir: "make the 210 banking pages stronger now"): who hires, banks near campus, class size (tools/school_deep.py).
// Every fact on a page must be in a data file, and every data row must carry its source.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
const read = p => fs.readFileSync(new URL("../" + p, import.meta.url), "utf8");
const J = f => JSON.parse(read(`guides/_src/${f}.json`));
const OUT = J("outcomes"), BANKS = J("bankoffices"), DEG = J("degrees"), PAY = J("scorecard");
const slugs = Object.keys(PAY.schools);
const page = Object.fromEntries(slugs.map(s => [s, read(`guides/${s}-investment-banking/index.html`)]));
const block = (s, k) => (page[s].match(new RegExp(`<!--${k}-->([\\s\\S]*?)<!--/${k}-->`)) || [])[1] || "";
const text = h => h.replace(/<style[\s\S]*?<\/style>/g, "").replace(/<[^>]+>/g, "").replace(/&amp;/g, "&").replace(/\s+/g, " ");
const flat = t => t.toLowerCase().replace(/[^a-z0-9]/g, "");

test("where grads go: only facts from the file, each with the school's own words and a link", () => {
  assert.ok(Object.keys(OUT).length >= 120);
  for (const s of slugs) {
    const b = block(s, "out"), o = OUT[s];
    if (!b) continue;
    assert.ok(o, `${s}: section without data`);
    const same = (f, li) => {
      if (f.text === li) return true;
      const [first, ...rest] = f.text.split(". "), head = first.replace(/\.$/, "") + ": "; // names added when the sentence has none
      const tail = rest.length ? " " + rest.join(". ") : "";
      if (f.kind !== "employers" || !li.startsWith(head) || !li.endsWith(tail)) return false;
      return li.slice(head.length, li.length - tail.length).replace(/\.$/, "") === f.employers.join(", ").replace(/, ([^,]*)$/, " and $1").replace(/\.$/, "");
    };
    for (const li of b.matchAll(/<li>([\s\S]*?)<\/li>/g)) assert.ok(o.facts.some(f => same(f, text(li[1]).trim())), `${s}: ${text(li[1])}`);
    assert.ok(o.facts.some(f => b.includes(f.url.replace(/&/g, "&amp;"))), `${s}: no source link`);
  }
  for (const [s, o] of Object.entries(OUT)) {
    assert.ok(slugs.includes(s) && o.facts.length && /^2026-/.test(o.checked), s);
    for (const f of o.facts) {
      assert.match(f.url, /^https?:\/\//); assert.ok(f.quote.length, s);
      const q = flat(f.quote.join(" "));
      for (const n of f.text.match(/\$[\d,.]*\d|\d[\d,.]*%/g) || []) assert.ok(q.includes(flat(n)), `${s}: ${n} is not in the quote`);
      for (const k of f.employers || []) assert.ok(q.includes(flat(k.split(" ")[0])), `${s}: ${k} is not in the quote`);
    }
    // a school never shows two lists of the same thing
    assert.ok((page[s].match(/<h2[^>]*>Where [^<]*graduates go<\/h2>/g) || []).length <= 1, `${s}: two outcome sections`);
  }
});

test("banks near campus: every bank and city is in the list, nearest first, distances right", () => {
  const rad = d => d * Math.PI / 180;
  const miles = (a, c) => { const [p, q] = [rad(a.lat), rad(c[0])], h = Math.sin((q - p) / 2) ** 2 + Math.cos(p) * Math.cos(q) * Math.sin(rad(c[1] - a.lon) / 2) ** 2; return 3959 * 2 * Math.asin(Math.sqrt(h)); };
  assert.equal(new Set(BANKS.banks.map(b => b.bank)).size, BANKS.banks.length, "a bank is listed twice");
  for (const b of BANKS.banks) for (const o of b.offices) { assert.match(o.url, /^https?:\/\//, b.bank); assert.ok(BANKS.places[`${o.city}, ${o.state}`], `${b.bank} ${o.city}`); }
  for (const s of slugs) {
    const rows = [...block(s, "near").matchAll(/<tr><td>(.*?)<\/td><td>(.*?)<\/td><td>(.*?)<\/td><\/tr>/g)];
    assert.ok(rows.length >= 3 && rows.length <= 5, `${s}: ${rows.length} rows`);
    const nearest = Object.entries(BANKS.places).filter(([k]) => BANKS.banks.some(b => b.offices.some(o => `${o.city}, ${o.state}` === k))).sort((a, b) => miles(PAY.schools[s], a[1]) - miles(PAY.schools[s], b[1]))[0][0];
    assert.equal(rows[0][1], nearest, `${s}: the first row must be the closest office we know`);
    let last = -1;
    for (const [, city, far, list] of rows) {
      const d = miles(PAY.schools[s], BANKS.places[city]);
      assert.ok(d >= last, `${s}: ${city} out of order`); last = d;
      if (far === "In town") assert.equal(city, `${DEG.schools[s].city}, ${PAY.schools[s].st}`, s);
      else assert.ok(Math.abs(+far.match(/\d+/)[0] - d) <= 1, `${s} ${city}: ${far} vs ${d.toFixed(1)}`);
      const m = text(list).match(/^(.*?)(?: and (\d+) more)?$/), here = BANKS.banks.filter(b => b.offices.some(o => `${o.city}, ${o.state}` === city));
      let shown = 0, left = m[1]; // names can hold a comma ("Lawrence, Evans & Co."), so take them out one by one
      for (const n of here.map(b => b.bank).sort((a, b) => b.length - a.length)) if (left.includes(n)) { shown++; left = left.replace(n, ""); }
      assert.match(left, /^[, ]*$/, `${s} ${city}: a bank that is not in the list: ${left}`);
      assert.equal(shown + +(m[2] || 0), here.length, `${s} ${city}: ${text(list)}`);
    }
  }
});

test("class size: the numbers are the school's own federal counts", () => {
  for (const s of slugs) {
    const t = text(block(s, "size")), d = DEG.schools[s]; if (!t) continue;
    const ok = new Set([d.fin, d.eco, d.bus, d.ms, d.fin + d.eco, d.fin_of, d.fin_rk].filter(x => x != null).map(x => x.toLocaleString("en-US")));
    for (const n of t.replace("2023-24", "").match(/\d[\d,]*(?=[\s,]|th|st|nd|rd)/g) || []) assert.ok(ok.has(n.replace(/,$/, "")), `${s}: ${n}`);
  }
  assert.match(text(block("ohio-state", "size")), /922 finance bachelor’s degrees in 2023-24, the most of any US college/);
});

test("the short answer is the school's own: no shared stock line, its nearest bank named, every page indexable", () => {
  const seen = new Set();
  for (const s of slugs) {
    const a = text((page[s].match(/Short answer<\/h3><p[^>]*>([\s\S]*?)<\/p>/) || [])[1] || "");
    assert.ok(a.length > 80, s); assert.ok(!seen.has(a), `${s}: same short answer as another page`); seen.add(a);
    assert.ok(!/noindex/.test(page[s]), s);
    assert.ok(BANKS.banks.some(b => a.includes(b.bank)) || !/closest bank/.test(a), `${s}: ${a}`);
    for (const k of ["out", "near", "size", "pay"]) assert.ok((page[s].match(new RegExp(`<!--${k}-->`, "g")) || []).length <= 1, `${s}: block ${k} twice`);
  }
});
