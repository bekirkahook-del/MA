// Development-only fake stores (served when ALLOW_LOCAL_CRAWL is set), so the crawler, catalog,
// chatbot and in-chat cart can be tested end to end without touching any real business.
//
//   /sample-shop/      "Trailhead Outfitters": Shopify-style store with /products.json, variants,
//                      sale prices, sold-out items, and a working /cart/add.js + /cart.js.
//   /sample-store/     "Copper Kettle Coffee": a store that only publishes schema.org product
//                      data on its pages (like most Squarespace / Wix / custom stores).

const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

let vid = 40001000;
const v = (title, price, opts = {}) => ({ id: vid++, title, price: price.toFixed(2), compare_at_price: opts.was ? opts.was.toFixed(2) : null, available: opts.out !== true, sku: "" });
const sizes = (list, price, opts = {}) => list.map((s) => v(s, price, { was: opts.was, out: (opts.out || []).includes(s) }));

const SHOP = [
  { title: "Summit Waterproof Hiking Boots", type: "Footwear", tags: ["hiking", "waterproof", "boots", "leather"], color: "#7c4a2d",
    body: "<p>Full-grain leather boots with a waterproof, breathable membrane and a grippy Vibram sole. Built for rocky trails and wet days. Fits true to size; if you're between sizes, size up for thick socks.</p>",
    variants: sizes(["US 8", "US 9", "US 10", "US 11", "US 12"], 149, { was: 179, out: ["US 11"] }) },
  { title: "Trail Runner Lightweight Shoes", type: "Footwear", tags: ["running", "trail", "lightweight"], color: "#2d6a7c",
    body: "<p>Light, quick-drying trail runners with a rock plate. Great for fast hikes and summer trails. Not waterproof.</p>",
    variants: sizes(["US 8", "US 9", "US 10", "US 11"], 119) },
  { title: "Merino Wool Hiking Socks (3-Pack)", type: "Socks", tags: ["hiking", "socks", "merino", "wool"], color: "#5b6b3a",
    body: "<p>Cushioned merino socks that stay warm when wet and don't hold odor. The best partner for any hiking boot.</p>",
    variants: sizes(["S", "M", "L"], 32) },
  { title: "Ridgeline 3-Layer Rain Jacket", type: "Jackets", tags: ["rain", "waterproof", "jacket", "shell"], color: "#1f3a5f",
    body: "<p>Fully seam-sealed 3-layer waterproof shell with pit zips and a helmet-compatible hood. Packs into its own pocket. 20,000 mm waterproof rating.</p>",
    variants: ["Navy / S", "Navy / M", "Navy / L", "Red / S", "Red / M", "Red / L"].map((t) => v(t, 229, { out: t === "Red / M" })) },
  { title: "Cloudrest Down Puffer Jacket", type: "Jackets", tags: ["insulated", "down", "warm", "winter", "jacket"], color: "#3a3a3a",
    body: "<p>800-fill responsibly sourced down, warm to about 20°F when layered. Water-resistant shell. Not for heavy rain: wear a rain shell over it.</p>",
    variants: sizes(["S", "M", "L", "XL"], 189, { was: 249 }) },
  { title: "Daypack 24L", type: "Backpacks", tags: ["backpack", "day hike", "hydration"], color: "#b5532b",
    body: "<p>A comfortable 24 liter daypack with a ventilated back panel, hydration sleeve and rain cover. Perfect for day hikes and travel.</p>",
    variants: [v("Default Title", 89)] },
  { title: "Expedition Pack 60L", type: "Backpacks", tags: ["backpack", "backpacking", "multi-day"], color: "#4b5d3a",
    body: "<p>An adjustable 60 liter pack for 3-7 day trips, with a load-lifting frame and hip-belt pockets.</p>",
    variants: [v("Default Title", 259)] },
  { title: "Alpine 2-Person Tent", type: "Tents", tags: ["tent", "camping", "backpacking", "3-season"], color: "#c08a1e",
    body: "<p>Freestanding 3-season tent for two, 4 lb 2 oz. Two doors, two vestibules, sets up in 3 minutes.</p>",
    variants: [v("Default Title", 329)] },
  { title: "Ultralight 1-Person Tent", type: "Tents", tags: ["tent", "ultralight", "backpacking"], color: "#8a6d1e",
    body: "<p>Just 2 lb. Trekking-pole supported single-wall shelter for minimalist hikers.</p>",
    variants: [v("Default Title", 279, { out: true })] },
  { title: "Featherlite 20°F Sleeping Bag", type: "Sleeping Bags", tags: ["sleeping bag", "camping", "backpacking", "down"], color: "#4a3a6b",
    body: "<p>Down mummy bag rated to 20°F, 2 lb 6 oz, compresses to the size of a loaf of bread.</p>",
    variants: ["Regular", "Long"].map((t) => v(t, t === "Long" ? 219 : 199)) },
  { title: "Insulated Water Bottle 32 oz", type: "Accessories", tags: ["bottle", "hydration", "gift"], color: "#2b7a78",
    body: "<p>Keeps drinks cold for 24 hours or hot for 12. Dishwasher safe.</p>",
    variants: ["Forest", "Sky", "Sand"].map((t) => v(t, 34)) },
  { title: "Carbon Trekking Poles (Pair)", type: "Accessories", tags: ["trekking poles", "hiking", "knees"], color: "#444f5a",
    body: "<p>Carbon fiber poles, 7.5 oz each, quick-lock adjustment. They take pressure off your knees on descents.</p>",
    variants: [v("Default Title", 99)] },
  { title: "Rechargeable 400-Lumen Headlamp", type: "Accessories", tags: ["headlamp", "light", "camping", "gift"], color: "#d4a017",
    body: "<p>USB-C rechargeable, red night mode, waterproof IPX4. Up to 40 hours on low.</p>",
    variants: [v("Default Title", 45)] },
  { title: "Compact Camp Stove", type: "Cooking", tags: ["stove", "camping", "cooking"], color: "#9c3d2e",
    body: "<p>Boils a liter in 3.5 minutes. Fits inside most pots. Fuel canister sold separately.</p>",
    variants: [v("Default Title", 59)] },
  { title: "Gift Card", type: "Gift Cards", tags: ["gift", "gift card"], color: "#1f6f50",
    body: "<p>Delivered by email instantly. Never expires.</p>",
    variants: [25, 50, 100].map((n) => v(`$${n}`, n)) },
].map((p, i) => ({
  id: 7001000 + i,
  title: p.title,
  handle: p.title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, ""),
  body_html: p.body,
  vendor: "Trailhead Outfitters",
  product_type: p.type,
  tags: p.tags,
  variants: p.variants,
  images: [{ src: "" }],
  _color: p.color,
}));

const COFFEE = [
  { slug: "morning-ridge-blend", name: "Morning Ridge Blend", price: 17, desc: "Medium roast. Milk chocolate, toasted almond and a little brown sugar. Our most popular everyday coffee, great as drip or espresso.", color: "#6b4226" },
  { slug: "ethiopia-yirgacheffe", name: "Ethiopia Yirgacheffe", price: 21, desc: "Light roast single origin. Bright and floral with jasmine, lemon and bergamot. Best as pour-over.", color: "#a0522d" },
  { slug: "midnight-espresso", name: "Midnight Espresso", price: 18, desc: "Dark roast. Dark chocolate, molasses and smoke. Built for espresso and milk drinks.", color: "#2b1d14" },
  { slug: "swiss-water-decaf", name: "Swiss Water Decaf", price: 19, desc: "Medium roast decaf, chemical-free Swiss Water process. Caramel and walnut.", color: "#8b5e3c" },
  { slug: "colombia-huila", name: "Colombia Huila", price: 20, desc: "Medium-light single origin. Red apple, panela sugar and cocoa. Limited lot.", color: "#7a3e22", out: true },
  { slug: "pour-over-starter-kit", name: "Pour-Over Starter Kit", price: 45, desc: "Ceramic dripper, 100 filters and a 12 oz bag of Morning Ridge Blend. The perfect gift for someone getting into coffee.", color: "#c8a27a" },
];

function svg(color, label) {
  const initials = label.split(/\s+/).filter((w) => /^[A-Za-z]/.test(w)).slice(0, 2).map((w) => w[0]).join("").toUpperCase();
  return `<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600" viewBox="0 0 600 600"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${color}"/><stop offset="1" stop-color="#111"/></linearGradient></defs><rect width="600" height="600" fill="url(#g)"/><text x="300" y="330" font-family="Arial,sans-serif" font-size="150" font-weight="700" fill="rgba(255,255,255,.85)" text-anchor="middle">${esc(initials)}</text></svg>`;
}

const page = (title, body, head = "") => `<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>${esc(title)}</title>${head}
<style>body{font-family:system-ui,sans-serif;margin:0;color:#1d2327;background:#fafaf7}header,main,footer{max-width:1040px;margin:0 auto;padding:18px 24px}header a{margin-right:16px;color:#1d2327}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:18px}.grid a{text-decoration:none;color:inherit;background:#fff;border:1px solid #e5e5e0;border-radius:12px;padding:12px}.grid img{width:100%;border-radius:8px}.price s{color:#888;margin-left:6px}</style></head><body>${body}</body></html>`;

const cart = new Map(); // variantId -> quantity (one shared cart: dev only)

function cartJson() {
  const items = [];
  let total = 0;
  for (const [variantId, quantity] of cart) {
    const p = SHOP.find((x) => x.variants.some((vv) => vv.id === variantId));
    if (!p) continue;
    const vv = p.variants.find((x) => x.id === variantId);
    const cents = Math.round(Number(vv.price) * 100);
    total += cents * quantity;
    items.push({ id: variantId, variant_id: variantId, quantity, title: vv.title === "Default Title" ? p.title : `${p.title} - ${vv.title}`, product_title: p.title, price: cents, line_price: cents * quantity, url: `/products/${p.handle}` });
  }
  return { token: "dev", item_count: items.reduce((s, i) => s + i.quantity, 0), items, total_price: total, currency: "USD" };
}

async function body(req) {
  const parts = [];
  for await (const c of req) parts.push(c);
  const raw = Buffer.concat(parts).toString("utf8");
  try { return JSON.parse(raw); } catch { return Object.fromEntries(new URLSearchParams(raw)); }
}

/** Returns true if the request was a dev sample request and has been answered. */
export async function handleSample(req, res, url) {
  const p = url.pathname;
  const html = (s) => { res.writeHead(200, { "content-type": "text/html; charset=utf-8" }); res.end(s); return true; };
  const json = (o, status = 200) => { res.writeHead(status, { "content-type": "application/json; charset=utf-8" }); res.end(JSON.stringify(o)); return true; };

  // ---- Trailhead Outfitters (Shopify-style)
  const shopHead = `<link rel="preconnect" href="https://cdn.shopify.com"><script>window.Shopify = window.Shopify || {}; Shopify.shop = "trailhead-outfitters.myshopify.com"; Shopify.currency = {"active":"USD","rate":"1.0"};</script>`;
  const nav = `<header><b>Trailhead Outfitters</b> · <a href="/sample-shop/">Shop</a><a href="/sample-shop/pages/shipping-returns">Shipping &amp; returns</a><a href="/sample-shop/pages/about">About</a><a href="/cart">Cart</a></header>`;
  const imgFor = (prod) => `/sample-shop/img/${prod.handle}.svg`;
  const withImages = (prod) => ({ ...prod, images: [{ src: `${url.origin}${imgFor(prod)}` }], _color: undefined });

  if (p === "/sample-shop/" || p === "/sample-shop") {
    return html(page("Trailhead Outfitters | Outdoor gear for every trail", `${nav}<main><h1>Gear for every trail</h1><p>Family-owned outdoor shop in Boulder, Colorado since 2011. Free shipping on orders over $75. Free 30-day returns.</p>
<div class="grid">${SHOP.map((x) => `<a href="/products/${x.handle}"><img src="${imgFor(x)}" alt="${esc(x.title)}"><b>${esc(x.title)}</b><div class="price">$${x.variants[0].price}${x.variants[0].compare_at_price ? `<s>$${x.variants[0].compare_at_price}</s>` : ""}</div></a>`).join("")}</div></main>
<footer>© ${new Date().getFullYear()} Trailhead Outfitters · 1420 Pearl St, Boulder, CO · (303) 555-0187 · hello@trailhead-example.com</footer>`, shopHead));
  }
  if (p === "/sample-shop/pages/shipping-returns") {
    return html(page("Shipping & Returns | Trailhead Outfitters", `${nav}<main><h1>Shipping &amp; returns</h1>
<h2>Shipping</h2><p>Free standard shipping on US orders over $75; otherwise $7.95. Standard shipping takes 3-5 business days. Express (1-2 business days) is $19.95. Orders placed before 1pm Mountain time ship the same day.</p>
<h2>Returns</h2><p>Free returns within 30 days for unused gear in original condition. Boots and shoes can be returned if worn indoors only. Refunds go back to your original payment method within 5 business days of us receiving the item.</p>
<h2>Exchanges</h2><p>Need a different size? Exchanges are free: start one from your order confirmation email.</p></main>`, shopHead));
  }
  if (p === "/sample-shop/pages/about") {
    return html(page("About | Trailhead Outfitters", `${nav}<main><h1>About us</h1><p>Trailhead Outfitters is a family-owned gear shop on Pearl Street in Boulder, open daily 9am-7pm. Our staff hike, climb and camp every weekend and test everything we sell. Come in for a free boot fitting.</p></main>`, shopHead));
  }
  let m;
  if ((m = p.match(/^\/sample-shop\/img\/([\w-]+)\.svg$/))) {
    const prod = SHOP.find((x) => x.handle === m[1]);
    res.writeHead(prod ? 200 : 404, { "content-type": "image/svg+xml", "cache-control": "public, max-age=3600" });
    res.end(prod ? svg(prod._color, prod.title) : "");
    return true;
  }
  if (p === "/products.json") {
    const limit = Math.min(Number(url.searchParams.get("limit")) || 30, 250);
    const pageNo = Math.max(Number(url.searchParams.get("page")) || 1, 1);
    return json({ products: SHOP.slice((pageNo - 1) * limit, pageNo * limit).map(withImages) });
  }
  if ((m = p.match(/^\/products\/([\w-]+)$/))) {
    const prod = SHOP.find((x) => x.handle === m[1]);
    if (!prod) return false;
    const first = prod.variants[0];
    return html(page(`${prod.title} | Trailhead Outfitters`, `${nav}<main><img src="${imgFor(prod)}" alt="" width="320"><h1>${esc(prod.title)}</h1><p class="price">$${first.price}${first.compare_at_price ? `<s>$${first.compare_at_price}</s>` : ""}</p>${prod.body_html}
${prod.variants.length > 1 ? `<p>Options: ${prod.variants.map((x) => esc(x.title) + (x.available ? "" : " (sold out)")).join(", ")}</p>` : ""}<p><a href="/sample-shop/pages/shipping-returns">Free shipping over $75 and 30-day returns</a></p></main>`, shopHead));
  }
  if (p === "/cart.js") return json(cartJson());
  if (p === "/cart/add.js" && req.method === "POST") {
    const b = await body(req);
    const items = b.items || [{ id: b.id, quantity: b.quantity }];
    for (const it of items) {
      const id = Number(it.id);
      const prod = SHOP.find((x) => x.variants.some((vv) => vv.id === id));
      const vv = prod?.variants.find((x) => x.id === id);
      if (!vv) return json({ status: 404, message: "Cart Error", description: "Variant not found" }, 404);
      if (!vv.available) return json({ status: 422, message: "Cart Error", description: `${prod.title} is sold out.` }, 422);
      cart.set(id, (cart.get(id) || 0) + Math.max(1, Number(it.quantity) || 1));
    }
    return json({ items: cartJson().items });
  }
  if (p === "/cart" || p === "/checkout") {
    const c = cartJson();
    return html(page("Cart | Trailhead Outfitters", `${nav}<main><h1>${p === "/checkout" ? "Checkout (demo)" : "Your cart"}</h1>${c.items.length ? `<ul>${c.items.map((i) => `<li>${i.quantity} × ${esc(i.title)}: $${(i.line_price / 100).toFixed(2)}</li>`).join("")}</ul><p><b>Total: $${(c.total_price / 100).toFixed(2)}</b></p>` : "<p>Your cart is empty.</p>"}<p>This is a fake test store. Nothing is sold.</p></main>`, shopHead));
  }

  // ---- Copper Kettle Coffee (page data only)
  const cNav = `<header><b>Copper Kettle Coffee Roasters</b> · <a href="/sample-store/">Home</a><a href="/sample-store/shop.html">Shop coffee</a><a href="/sample-store/brewing.html">Brewing guide</a></header>`;
  if (p === "/sample-store/" || p === "/sample-store" || p === "/sample-store/index.html") {
    return html(page("Copper Kettle Coffee Roasters | Small-batch coffee, roasted in Portland", `${cNav}<main><h1>Small-batch coffee, roasted every Monday in Portland, Oregon</h1><p>We roast to order and ship within 48 hours of roasting. Free shipping on orders of 2 bags or more. Subscribe and save 10%.</p><p><a href="/sample-store/shop.html">Shop all coffee</a></p></main>`));
  }
  if (p === "/sample-store/shop.html") {
    return html(page("Shop | Copper Kettle Coffee", `${cNav}<main><h1>Shop</h1><div class="grid">${COFFEE.map((c) => `<a href="/sample-store/product/${c.slug}.html"><img src="/sample-store/img/${c.slug}.svg" alt=""><b>${esc(c.name)}</b><div class="price">$${c.price}</div></a>`).join("")}</div></main>`));
  }
  if (p === "/sample-store/brewing.html") {
    return html(page("Brewing guide | Copper Kettle Coffee", `${cNav}<main><h1>Brewing guide</h1><h2>Pour-over</h2><p>Use 22 g of coffee to 350 g of water at 200°F, medium-fine grind, total time about 3 minutes.</p><h2>French press</h2><p>Coarse grind, 30 g to 500 g water, steep 4 minutes.</p><h2>Grinding</h2><p>Every bag comes whole bean unless you choose a grind at checkout (drip, espresso, French press).</p></main>`));
  }
  if ((m = p.match(/^\/sample-store\/img\/([\w-]+)\.svg$/))) {
    const c = COFFEE.find((x) => x.slug === m[1]);
    res.writeHead(c ? 200 : 404, { "content-type": "image/svg+xml" });
    res.end(c ? svg(c.color, c.name) : "");
    return true;
  }
  if ((m = p.match(/^\/sample-store\/product\/([\w-]+)\.html$/))) {
    const c = COFFEE.find((x) => x.slug === m[1]);
    if (!c) return false;
    const ld = {
      "@context": "https://schema.org",
      "@type": "Product",
      name: c.name,
      description: c.desc,
      image: `${url.origin}/sample-store/img/${c.slug}.svg`,
      brand: { "@type": "Brand", name: "Copper Kettle" },
      category: c.slug.includes("kit") ? "Brewing gear" : "Coffee",
      offers: { "@type": "Offer", price: c.price.toFixed(2), priceCurrency: "USD", availability: c.out ? "https://schema.org/OutOfStock" : "https://schema.org/InStock", url: `${url.origin}${p}` },
    };
    return html(page(`${c.name} | Copper Kettle Coffee`, `${cNav}<main><h1>${esc(c.name)}</h1><p>$${c.price} · 12 oz bag</p><p>${esc(c.desc)}</p></main>`, `<script type="application/ld+json">${JSON.stringify(ld)}</script>`));
  }
  return false;
}
