// Regression checks for the PR #5 review findings. Each one failed before its fix.
// Run: node test/review-fixes-check.mjs   (starts its own tiny local site; no dev server needed)
process.env.ALLOW_LOCAL_CRAWL = "1";
const http = await import("node:http");
const { isDefaultPassword, adminAllowed, startupProblem, safeWebUrl } = await import("../src/security.js");
const { decodeEntities, crawlSite } = await import("../src/crawler.js");
const { checkDraft } = await import("../src/deliverability.js");
const { buildCatalog } = await import("../src/catalog.js");
const { runTool } = await import("../src/ai.js");

let failed = 0;
const expect = (cond, what, detail = "") => {
  console.log(`  ${cond ? "PASS" : "FAIL"}  ${what}${cond ? "" : `  ${detail}`}`);
  if (!cond) failed++;
};
const fakeReq = (ip, headers = {}) => ({ socket: { remoteAddress: ip }, headers });

// P1: default admin password
console.log("Default admin password");
expect(isDefaultPassword("change-me") && isDefaultPassword("") && isDefaultPassword(undefined), "change-me, empty and unset count as default");
expect(!isDefaultPassword("k3!v9-long-secret"), "a real password is not default");
expect(!adminAllowed({ password: "change-me", req: fakeReq("203.0.113.9") }), "remote visitor can't use the default password");
expect(!adminAllowed({ password: "change-me", req: fakeReq("127.0.0.1", { "x-forwarded-for": "203.0.113.9" }) }), "a proxied remote visitor can't either");
expect(adminAllowed({ password: "change-me", req: fakeReq("::ffff:127.0.0.1") }), "this computer can, for local development");
expect(adminAllowed({ password: "k3!v9-long-secret", req: fakeReq("203.0.113.9") }), "a real password works from anywhere");
expect(Boolean(startupProblem({ password: "change-me", publicUrl: "https://chat.webassociates.co" })), "refuses to start publicly with the default");
expect(!startupProblem({ password: "change-me", publicUrl: "http://localhost:8787" }), "still starts locally with the default");

// P1: unsafe product links
console.log("Unsafe links");
expect(safeWebUrl("javascript:alert(1)") === "" && safeWebUrl("data:text/html,x") === "", "javascript: and data: links are refused");
expect(safeWebUrl("https://shop.test/p/1") === "https://shop.test/p/1", "https links pass");
const cat = await buildCatalog({
  finalUrl: "https://shop.test/", homeHtml: "", allowed: () => true,
  products: [
    { name: "Good", url: "https://shop.test/products/good", image: "https://shop.test/a.jpg", price: 10, currency: "USD" },
    { name: "Evil", url: "javascript:alert(document.cookie)", image: "javascript:x", price: 5, currency: "USD" },
  ],
});
expect(cat.products.length === 1 && cat.products[0].name === "Good", "catalog drops products whose link isn't a web URL", JSON.stringify(cat.products.map((p) => p.url)));

// P2: crawl robustness
console.log("Crawl robustness");
let threw = null;
try { decodeEntities("a &#99999999; b &#xD800; c &#65;"); } catch (e) { threw = e; }
expect(!threw && decodeEntities("&#99999999;&#65;") === "&#99999999;A", "out-of-range entities don't throw", threw?.message);
const site = http.createServer((req, res) => {
  if (req.url === "/sitemap.xml") {
    res.writeHead(200, { "content-type": "application/xml" });
    return res.end(`<urlset><url><loc>http://[::1</loc></url><url><loc>https://a:b:c:d:e</loc></url><url><loc>http://127.0.0.1:${site.address().port}/about</loc></url></urlset>`);
  }
  if (req.url === "/robots.txt") { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "content-type": "text/html" });
  res.end(`<html><head><title>Test &#99999999; Co</title></head><body><h1>Welcome</h1><p>${"We fix bikes in town. ".repeat(20)}</p><a href="/about">About</a></body></html>`);
});
await new Promise((r) => site.listen(0, "127.0.0.1", r));
let crawl = null;
threw = null;
try { crawl = await crawlSite(`http://127.0.0.1:${site.address().port}/`, { maxPages: 5 }); } catch (e) { threw = e; }
site.close();
expect(!threw && crawl?.ok, "a malformed sitemap and bad entity don't fail the crawl", threw?.message || crawl?.reason);
expect(crawl?.pages?.length >= 2, `still crawls the valid sitemap pages (${crawl?.pages?.length})`);

// P2: lead save failure
console.log("Lead save failure");
let out = null;
threw = null;
try {
  out = await runTool({ name: "capture_lead", input: { name: "Sam Rivera", phone: "(217) 555-0199", need: "a quote" } }, {
    products: [], shown: new Map(), saveLead: async () => { throw new Error("disk full"); },
  });
} catch (e) { threw = e; }
expect(!threw && out?.isError, "a failed save comes back as a tool error, not a crash", threw?.message);

// P2: pre-send check placeholders
console.log("Pre-send placeholders");
const footer = "\n\nBekir\n80 W 11th Ave, Columbus, OH 43210\nNot interested? Reply \"no\" and I won't email again.";
let r = await checkDraft({ to: "a@gmail.com", subject: "a new website for you", body: `<div>Hi Maria,</div><p><strong>We rebuilt your site.</strong></p>${footer}` }, {});
expect(!r.checks.some((c) => c.id === "body-placeholder"), "HTML tags aren't placeholders", JSON.stringify(r.checks.filter((c) => c.level === "block")));
r = await checkDraft({ to: "a@gmail.com", subject: "a new website", body: `Hi <FIRST_NAME>, ${footer}` }, {});
expect(r.checks.some((c) => c.id === "body-placeholder"), "<FIRST_NAME> still is");

console.log(failed ? `\n${failed} failed` : "\nAll checks passed");
process.exit(failed ? 1 : 0);
