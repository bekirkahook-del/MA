// Dev check: a service business (the fake dentist) gets no store features, and its chat still answers.
import { crawlSite } from "../src/crawler.js";
import { buildCatalog } from "../src/catalog.js";
const base = process.env.BASE_URL || "http://localhost:8787";
const crawl = await crawlSite(`${base}/sample-business/`);
const cat = await buildCatalog(crawl);
console.log(`dentist: ${crawl.pages.length} pages, ${cat.products.length} products, platform ${cat.platform}`);
if (process.argv[2]) {
  const r = await fetch(`${base}/api/chat`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ botId: process.argv[2], sessionId: `svc-${Date.now()}`, message: "how much is whitening and do you have weekend hours?" }) });
  let text = "", other = [];
  for (const l of (await r.text()).split("\n")) if (l.startsWith("data: ")) { const e = JSON.parse(l.slice(6)); if (e.type === "text") text += e.text; else other.push(e.type + (e.sources ? " " + e.sources.map((s) => s.title).join(" / ") : "")); }
  console.log(text, "\n", other.join(", "));
}
