// BlueChip relaunch helper: right store only, every picture has its product, no double uploads.
import test from "node:test"; import assert from "node:assert/strict";
import { SHOP, snapshot, isTee, pictures, plan, mutation } from "../social/godsquad/store/relaunch.mjs";
const loc = n => ({ nodes: [{ location: { name: n, fulfillmentService: null } }] });
const store = () => ({ data: { shop: { myshopifyDomain: SHOP }, nodes: snapshot().map(p => ({ id: `gid://shopify/Product/${p.id}`, handle: p.handle, status: "ACTIVE", media: { nodes: [] },
  variants: { nodes: [{ price: p.variants[0].price, inventoryItem: { requiresShipping: isTee(p), inventoryLevels: loc(isTee(p) ? "Printful" : "Shop") } }] } })) } });
test("23 pictures, two per paid digital product plus the bundle math", () => {
  const paid = snapshot().filter(p => !isTee(p) && Number(p.variants[0].price) > 0), pics = pictures();
  assert.equal(pics.length, 23); assert.equal(paid.length, 11);
  for (const p of paid) for (const k of ["inside", "how"]) assert.ok(pics.some(x => x.file === `${p.handle}-${k}.png`), `${p.handle} ${k}`);
  assert.equal(new Set(pics.map(x => x.alt)).size, 23);
});
test("the wrong store stops the plan", () => {
  const a = store(); a.data.shop.myshopifyDomain = "other.myshopify.com"; assert.throws(() => plan(a), /wrong store/); assert.throws(() => plan({}), /wrong store/);
});
test("a clean store gets all 23 pictures and no flags", () => {
  const { uploads, flags } = plan(store()); assert.deepEqual(flags, []);
  assert.equal(uploads.flatMap(u => u.add).length, 23); assert.equal((mutation(uploads).match(/originalSource/g) || []).length, 23);
});
test("pictures already up are skipped, failed ones go again", () => {
  const a = store(), pics = pictures(); for (const n of a.data.nodes) n.media.nodes = pics.filter(x => x.id === n.id).map(x => ({ alt: x.alt, status: "READY" }));
  assert.equal(mutation(plan(a).uploads), ""); a.data.nodes.find(n => n.media.nodes.length).media.nodes[0].status = "FAILED";
  assert.equal(plan(a).uploads.flatMap(u => u.add).length, 1);
});
test("unlinked shirts, price changes and shipped files are flagged", () => {
  const a = store(), tee = a.data.nodes[snapshot().findIndex(isTee)], file = a.data.nodes[snapshot().findIndex(p => !isTee(p))];
  tee.variants.nodes[0].inventoryItem.inventoryLevels = loc("Shop"); tee.variants.nodes[0].price = "1.00"; file.variants.nodes[0].inventoryItem.requiresShipping = true;
  const f = plan(a).flags.join("\n"); assert.match(f, /not linked to Printful/); assert.match(f, /price changed/); assert.match(f, /marked as shipped/);
});
