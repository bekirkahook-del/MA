// Dec 30, 2026: the Blue Chip store answers 402 (unpaid Shopify bill). While /shop/ says closed, no page may link to it.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
const read = p => fs.readFileSync(new URL("../" + p, import.meta.url), "utf8");
const guides = [...read("tools/shop_build.py").split("GUIDE_BOX = {")[1].split("\n}")[0].matchAll(/^ {4}"([a-z0-9-]+)":/gm)].map(m => `guides/${m[1]}/index.html`);
const closed = read("shop/index.html").includes("<!--shop-closed-->");

test("store links are all on or all off, and the marks that bring them back are there", () => {
  assert.equal(guides.length, 6);
  for (const p of ["shop/index.html", "links/index.html", ...guides]) {
    assert.equal(read(p).includes("bluechipfinancial.myshopify.com"), !closed, p);
  }
  assert.ok(read("links/index.html").includes("<!--shop-->"));
  for (const p of guides) assert.equal(read(p).split("<!--shopbox-->").length, 2, p);
  assert.equal(read("llms-full.txt").includes("On our store, Blue Chip Financial."), !closed);
});
