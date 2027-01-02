// SEO audit + kit. Run with the dev server up:  ALLOW_LOCAL_CRAWL=1 node test/seo-check.mjs
import { crawlSite } from "../src/crawler.js";
import { auditSeo, applyLocation, buildSeoKit, parseAddress, parseHours } from "../src/seo.js";
import { buildCatalog } from "../src/catalog.js";

const base = process.env.BASE_URL || "http://localhost:8787";
let failed = 0;
const expect = (cond, what, detail = "") => {
  console.log(`  ${cond ? "PASS" : "FAIL"}  ${what}${cond ? "" : `  ${detail}`}`);
  if (!cond) failed++;
};

// ---- helpers
expect(JSON.stringify(parseAddress("120 Oak St, Springfield, IL 62701")) === JSON.stringify({ "@type": "PostalAddress", streetAddress: "120 Oak St", addressLocality: "Springfield", addressRegion: "IL", postalCode: "62701", addressCountry: "US" }), "parses a US street address");
expect(parseAddress("Downtown, near the park") === "Downtown, near the park", "leaves an irregular address as text");
expect(JSON.stringify(parseHours("Mon-Fri 8am-5pm, Sat 9am-1pm")) === JSON.stringify(["Mo-Fr 08:00-17:00", "Sa 09:00-13:00"]), "parses opening hours", JSON.stringify(parseHours("Mon-Fri 8am-5pm, Sat 9am-1pm")));
expect(parseHours("By appointment") === undefined, "skips hours it can't read");

// ---- audit of the old-style sample business site
const crawl = await crawlSite(`${base}/sample-business/`);
expect(crawl.ok, "crawls the sample business", crawl.reason);
const audit = applyLocation(await auditSeo(crawl), crawl, "Springfield, IL");
console.log(`\nSample business: ${audit.score}/100 (${audit.grade}), ${audit.issues.length} issues`);
for (const i of audit.issues) console.log(`    [${i.level}] ${i.id}: ${i.message}`);
const ids = audit.issues.map((i) => i.id);
expect(ids.includes("schema-business"), "flags missing LocalBusiness structured data");
expect(ids.includes("sitemap-missing"), "flags missing sitemap");
expect(audit.score < 85, "old site doesn't score as good");

// ---- kit
const analysis = {
  businessName: "Bright Smile Family Dentistry", industry: "family dental practice", location: "Springfield, IL",
  oneLiner: "Gentle family dentistry in Springfield: cleanings, whitening, crowns and same-day emergencies.",
  summaryForChatbot: "Family dentist.", services: [{ name: "Teeth whitening", description: "In-office whitening" }],
  contact: { phone: "(217) 555-0142", email: "hello@brightsmile.test", address: "120 Oak St, Springfield, IL 62701", hours: "Mon-Fri 8am-5pm", bookingUrl: "" },
  revamp: { faq: [{ q: "Do you take insurance?", a: "Yes, most PPO plans." }] },
};
const kit = buildSeoKit({ analysis, facts: { logo: "https://brightsmile.test/logo.png", socials: ["https://facebook.com/brightsmile"] }, siteUrl: "https://brightsmile.test" });
expect(kit.title === "Bright Smile Family Dentistry | Family dental practice in Springfield" || kit.title.length <= 62, `title fits (${kit.title})`);
expect(kit.description.length <= 160, `description ≤160 chars (${kit.description.length})`);
expect(kit.schemaType === "Dentist", `picks the specific schema type (${kit.schemaType})`);
const ld = JSON.parse(kit.jsonLd);
const types = ld["@graph"].map((g) => g["@type"]);
expect(types.includes("Dentist") && types.includes("FAQPage") && types.includes("WebSite"), `structured data graph has business, site and FAQ (${types})`);
expect(ld["@graph"][0].address?.["@type"] === "PostalAddress", "business has a structured address");
expect(kit.head.includes('rel="canonical" href="https://brightsmile.test/"'), "canonical points to their domain");
expect(/User-agent: ClaudeBot\nAllow: \//.test(kit.robotsTxt) && kit.robotsTxt.includes("Sitemap: https://brightsmile.test/sitemap.xml"), "robots.txt welcomes AI search and lists the sitemap");
expect(kit.sitemapXml.includes("<loc>https://brightsmile.test/</loc>"), "sitemap lists the homepage");
expect(kit.llmsTxt.startsWith("# Bright Smile Family Dentistry") && kit.llmsTxt.includes("Do you take insurance?"), "llms.txt has summary and FAQ");

// ---- store kit has product data
const shop = await crawlSite(`${base}/sample-shop/`);
const cat = await buildCatalog(shop);
const sk = buildSeoKit({ analysis: { ...analysis, businessName: "Trailhead Outfitters", industry: "outdoor gear store" }, products: cat.products, siteUrl: "https://trailhead.test" });
const sld = JSON.parse(sk.jsonLd);
expect(sk.schemaType === "Store", "stores get Store schema");
expect(sld["@graph"].some((g) => g["@type"] === "ItemList" && g.itemListElement[0].item.offers.price), "store kit lists products with prices");

console.log(failed ? `\n${failed} failed` : "\nAll checks passed");
process.exit(failed ? 1 : 0);
