// Dev check: crawl the two fake test stores and run product searches against them.
// Run with the server up in dev mode:  ALLOW_LOCAL_CRAWL=1 node test/catalog-check.mjs
import { crawlSite } from "../src/crawler.js";
import { buildCatalog, searchProducts, relatedProducts, catalogSummary, productForPage } from "../src/catalog.js";

const base = process.env.BASE_URL || "http://localhost:8787";
let failures = 0;
const expect = (cond, what) => {
  console.log(`  ${cond ? "PASS" : "FAIL"}  ${what}`);
  if (!cond) failures++;
};
const names = (r) => r.results.map((p) => p.name);

// ---- Shopify-style store
{
  const crawl = await crawlSite(`${base}/sample-shop/`);
  const cat = await buildCatalog(crawl);
  console.log(`\nTrailhead (shopify): ${crawl.pages.length} pages; ${catalogSummary(cat)}`);
  const ps = cat.products;
  expect(cat.source === "shopify-feed" && ps.length === 15, "reads all 15 products from the Shopify feed");
  expect(cat.currency === "USD", "detects the store currency");
  expect(crawl.pages.some((p) => p.url.includes("shipping-returns")), "knowledge base includes the shipping & returns page");
  const boots = searchProducts(ps, { query: "waterproof boots" });
  expect(names(boots)[0] === "Summit Waterproof Hiking Boots", `"waterproof boots" → ${names(boots)[0]}`);
  const jackets = searchProducts(ps, { query: "jacket", maxPrice: 200 });
  expect(names(jackets).length === 1 && names(jackets)[0].includes("Puffer"), `"jacket" under $200 → ${names(jackets).join(", ")}`);
  expect(names(searchProducts(ps, { query: "rain" }))[0].includes("Rain Jacket"), `"rain" finds the rain jacket`);
  expect(!names(searchProducts(ps, { query: "tent" })).includes("Ultralight 1-Person Tent"), "sold-out tent hidden by default");
  expect(names(searchProducts(ps, { query: "tent", inStockOnly: false })).includes("Ultralight 1-Person Tent"), "sold-out tent found when asked");
  const sale = names(searchProducts(ps, { query: "", onSaleOnly: true }));
  expect(sale.length === 2 && sale.every((n) => /Boots|Puffer/.test(n)), `on sale → ${sale.join(", ")}`);
  expect(names(searchProducts(ps, { query: "sock" }))[0].includes("Socks"), `"sock" finds socks (singular/plural)`);
  expect(names(searchProducts(ps, { query: "gift" })).includes("Gift Card"), `"gift" finds the gift card`);
  expect(searchProducts(ps, { query: "kayak" }).results.length === 0, `"kayak" finds nothing (store doesn't sell it)`);
  const b = boots.results[0];
  expect(b.price === 149 && b.compareAt === 179, "boots price $149, was $179");
  expect(b.variants.find((v) => v.title === "US 11")?.inStock === false, "size US 11 marked sold out");
  expect(b.cart?.platform === "shopify" && /^\d+$/.test(b.cart.variantId), "boots can be added to cart (variant id)");
  const rel = relatedProducts(ps, b.id).map((p) => p.name);
  expect(rel.length > 0 && !rel.some((n) => /Shoes|Boots/.test(n)) && rel.some((n) => /Socks/.test(n)), `related to boots (add-ons, not other shoes) → ${rel.join(", ")}`);
  expect(productForPage(ps, `${base}/products/daypack-24l`)?.name === "Daypack 24L", "recognizes the product page the visitor is on");
}

// ---- Page-data-only store
{
  const crawl = await crawlSite(`${base}/sample-store/`);
  const cat = await buildCatalog(crawl);
  console.log(`\nCopper Kettle (page data): ${crawl.pages.length} pages; ${catalogSummary(cat)}`);
  const ps = cat.products;
  expect(cat.source === "page-data" && ps.length === 6, `reads 6 products from page data (got ${ps.length})`);
  expect(names(searchProducts(ps, { query: "espresso" }))[0] === "Midnight Espresso", `"espresso" → Midnight Espresso`);
  expect(names(searchProducts(ps, { query: "decaf" }))[0] === "Swiss Water Decaf", `"decaf" → Swiss Water Decaf`);
  expect(searchProducts(ps, { query: "colombia" }).results.length === 0, "out-of-stock Colombia hidden by default");
  expect(ps.find((p) => p.name === "Colombia Huila")?.inStock === false, "Colombia marked out of stock");
  expect(names(searchProducts(ps, { query: "gift" }))[0] === "Pour-Over Starter Kit", `"gift" → Pour-Over Starter Kit`);
  expect(ps.every((p) => p.image && p.price > 0 && p.currency === "USD"), "every product has image, price, currency");
}

console.log(failures ? `\n${failures} FAILED` : "\nAll checks passed");
process.exit(failures ? 1 : 0);
