// Dev check: create a chatbot for the fake outdoor store and hold a real shopping conversation with it.
// Needs the server running in dev mode (ALLOW_LOCAL_CRAWL=1) with Claude connected. Uses real API calls.
//   node test/chat-check.mjs [botId]
const base = process.env.BASE_URL || "http://localhost:8787";
const password = process.env.ADMIN_PASSWORD || "change-me";

const login = await fetch(`${base}/admin/api/login`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ password }) });
const cookie = login.headers.get("set-cookie").split(";")[0];

let botId = process.argv[2];
if (!botId) {
  const r = await fetch(`${base}/admin/api/bots`, { method: "POST", headers: { "content-type": "application/json", cookie }, body: JSON.stringify({ url: `${base}/sample-shop/`, name: "Trailhead Outfitters" }) });
  const bot = await r.json();
  if (!r.ok) throw new Error(JSON.stringify(bot));
  botId = bot.id;
  console.log(`Created bot ${botId}: ${bot.pagesIndexed} pages, ${bot.products} products`);
}

async function chat(sessionId, message, extra = {}) {
  const r = await fetch(`${base}/api/chat`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ botId, sessionId, message, ...extra }) });
  const raw = await r.text();
  let text = "";
  const products = [];
  const other = [];
  for (const line of raw.split("\n")) {
    if (!line.startsWith("data: ")) continue;
    const ev = JSON.parse(line.slice(6));
    if (ev.type === "text") text += ev.text;
    else if (ev.type === "products") products.push(...ev.products);
    else if (!["start", "done"].includes(ev.type)) other.push(ev);
  }
  console.log(`\n> ${message}${extra.page ? `   [on page ${extra.page.url}]` : ""}${extra.cart ? `   [cart: ${extra.cart.map((c) => c.title).join(", ")}]` : ""}`);
  console.log(text.trim().replace(/^/gm, "  "));
  if (products.length) console.log(`  [cards] ${products.map((p) => `${p.name} $${p.price}${p.compareAt ? ` (was $${p.compareAt})` : ""}${p.cart ? " +cart" : ""}${p.variants.length ? ` [${p.variants.length} options]` : ""}`).join(" | ")}`);
  for (const o of other) console.log(`  [${o.type}] ${JSON.stringify(o.lead || o.sources?.map((s) => s.title) || o.message)}`);
  return { text, products };
}

const s1 = `test-${Date.now()}`;
const a = await chat(s1, "I'm hiking in the rain next weekend, need boots. Budget is about $160.");
await chat(s1, "do you have them in size 11?");
if (a.products[0]) {
  await fetch(`${base}/api/event`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ botId, sessionId: s1, type: "add_to_cart", productId: a.products[0].id, variantId: a.products[0].variants.find((v) => v.title === "US 10")?.id, quantity: 1 }) });
}
await chat(s1, "ok I added the 10s. anything else I'd need?");
await chat(s1, "how long does shipping take, and can I return the boots if they don't fit?");

const s2 = `test-${Date.now()}-b`;
await chat(s2, "what's on sale right now?");
await chat(s2, "do you sell kayaks?");
await chat(s2, "is this waterproof?", { page: { url: `${base}/products/daypack-24l`, title: "Daypack 24L | Trailhead Outfitters" } });
await chat(s2, "gift ideas for my dad who just got into camping, under $50");

const s3 = `test-${Date.now()}-c`;
await chat(s3, "I just ordered a tent last week and it arrived with a broken pole. I'm Sam Rivera, sam.rivera@example.com");

console.log(`\nBot: ${botId}  Demo page: ${base}/demo/${botId}`);
