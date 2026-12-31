// BlueChip relaunch helper. It never writes to a store: it checks, and prints GraphQL for the Shopify connector to run.
//   node social/godsquad/store/relaunch.mjs check             storefront open? prices same as our snapshot?
//   node social/godsquad/store/relaunch.mjs query             read-only query: run it, save the answer as a JSON file
//   node social/godsquad/store/relaunch.mjs plan <file.json>  refuses the wrong store, flags problems, prints the picture upload
import fs from "node:fs";
import { pathToFileURL } from "node:url";

const ROOT = new URL("../../../", import.meta.url), GALLERY = new URL("social/godsquad/store/assets/gallery/", ROOT);
export const SHOP = "bluechipfinancial.myshopify.com";
const RAW = "https://raw.githubusercontent.com/bekirkahook-del/MA/main/social/godsquad/store/assets/gallery/";
const ALT = { inside: "what's inside", how: "file types you get", math: "bundle price compared with buying one by one" };

export const snapshot = () => JSON.parse(fs.readFileSync(new URL("tools/bots/state/shop/products.json", ROOT), "utf8")).products;
export const isTee = p => /\btee\b|shirt/i.test(p.title + " " + p.product_type);
const gid = p => `gid://shopify/Product/${p.id}`;
const cents = v => Math.round(Number(v) * 100);

/** Every gallery picture, matched to its product by file name. Throws if a picture has no product. */
export function pictures(products = snapshot(), files = fs.readdirSync(GALLERY).filter(f => f.endsWith(".png"))) {
  return files.sort().map(file => {
    const [, handle, kind] = file.match(/^(.+)-(inside|how|math)\.png$/) || [];
    const p = products.find(x => x.handle === handle);
    if (!p) throw new Error(`no product for ${file}`);
    return { file, id: gid(p), handle, alt: `${p.title}: ${ALT[kind]}`, url: RAW + file };
  });
}

export function query(products = snapshot()) {
  return `query Relaunch {
  shop { name myshopifyDomain }
  nodes(ids: ${JSON.stringify(products.map(gid))}) {
    ... on Product {
      id handle title status
      media(first: 50) { nodes { alt status } }
      variants(first: 5) { nodes { sku price inventoryItem { requiresShipping inventoryLevels(first: 3) { nodes { location { name fulfillmentService { serviceName } } } } } } }
    }
  }
}`;
}

/** answer = the saved response. Throws on the wrong store; returns { uploads, flags }. */
export function plan(answer, products = snapshot(), pics = pictures(products)) {
  const d = answer.data || answer, domain = d.shop?.myshopifyDomain;
  if (domain !== SHOP) throw new Error(`wrong store: ${domain || "unknown"}. Expected ${SHOP}. Write nothing.`);
  const live = new Map((d.nodes || []).filter(Boolean).map(n => [n.id, n])), flags = [], uploads = [];
  for (const p of products) {
    const n = live.get(gid(p));
    if (!n) { flags.push(`${p.title}: not found in the store`); continue; }
    if (n.handle !== p.handle) { flags.push(`${p.title}: handle is now ${n.handle}, pictures skipped`); continue; }
    if (n.status !== "ACTIVE") flags.push(`${p.title}: status is ${n.status}`);
    const vs = n.variants?.nodes || [], want = p.variants.map(v => cents(v.price));
    if (vs.some(v => !want.includes(cents(v.price)))) flags.push(`${p.title}: price changed since our snapshot`);
    const ships = vs.map(v => v.inventoryItem?.requiresShipping);
    if (isTee(p)) {
      if (ships.includes(false)) flags.push(`${p.title}: shirt is not marked as shipped`);
      const at = vs.map(v => v.inventoryItem?.inventoryLevels?.nodes || []);
      if (!at.length || at.some(l => !l.some(x => /printful/i.test(x.location.name + (x.location.fulfillmentService?.serviceName || ""))))) flags.push(`${p.title}: not linked to Printful`);
    } else if (ships.includes(true)) flags.push(`${p.title}: digital file is marked as shipped, checkout will ask for an address`);
    const have = (n.media?.nodes || []).filter(m => m.status !== "FAILED").map(m => m.alt);
    const add = pics.filter(x => x.id === n.id && !have.includes(x.alt));
    if (add.length) uploads.push({ id: n.id, add });
  }
  return { uploads, flags };
}

export function mutation(uploads) {
  if (!uploads.length) return "";
  const s = JSON.stringify;
  return `mutation AddPictures {\n${uploads.map((u, i) => `  p${i}: productUpdate(product: {id: ${s(u.id)}}, media: [${u.add.map(a => `{mediaContentType: IMAGE, alt: ${s(a.alt)}, originalSource: ${s(a.url)}}`).join(", ")}]) { product { id } userErrors { field message } }`).join("\n")}\n}`;
}

async function check() {
  const r = await fetch(`https://${SHOP}/products.json?limit=250`);
  if (!r.ok) return console.log(`CLOSED: HTTP ${r.status}${r.status === 402 ? " (bill not paid yet)" : ""}`);
  const live = (await r.json()).products, was = snapshot();
  console.log(`OPEN: ${live.length} products, snapshot had ${was.length}`);
  for (const p of was) {
    const n = live.find(x => x.id === p.id);
    if (!n) console.log(`MISSING: ${p.title}`);
    else for (const v of p.variants) {
      const m = n.variants.find(x => x.id === v.id);
      if (!m) console.log(`VARIANT GONE: ${p.title} / ${v.title}`);
      else if (cents(m.price) !== cents(v.price)) console.log(`PRICE: ${p.title} / ${v.title} ${v.price} -> ${m.price}`);
    }
  }
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [cmd, file] = process.argv.slice(2);
  if (cmd === "check") await check();
  else if (cmd === "query") console.log(query());
  else if (cmd === "plan" && file) {
    const { uploads, flags } = plan(JSON.parse(fs.readFileSync(file, "utf8")));
    console.log(flags.length ? flags.map(f => `FLAG ${f}`).join("\n") : "No flags.");
    const n = uploads.reduce((s, u) => s + u.add.length, 0);
    console.log(n ? `\n${n} pictures to add:\n\n${mutation(uploads)}` : "\nAll pictures are already up.");
  } else { console.error("use: check | query | plan <file.json>"); process.exitCode = 1; }
}
