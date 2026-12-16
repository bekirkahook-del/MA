// SEO for client sites: the same playbook we run on our own sites.
//   auditSeo(crawl)   -> what their current site is missing (score + issues), read-only
//   buildSeoKit(...)  -> everything the rebuilt site ships with: title/description, canonical,
//                        social cards, LocalBusiness/Store + FAQ + product structured data,
//                        robots.txt that welcomes AI search, sitemap.xml and llms.txt.
import { fetchText } from "./crawler.js";
import { formatPrice } from "./catalog.js";

const AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-User", "Claude-SearchBot", "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot-Extended"];
const LOCAL_TYPES = /LocalBusiness|Organization|Store|Restaurant|Dentist|Physician|MedicalBusiness|LegalService|Attorney|AutoRepair|HomeAndConstructionBusiness|Plumber|Electrician|HVACBusiness|RoofingContractor|BeautySalon|HairSalon|DaySpa|HealthClub|ProfessionalService|FinancialService|RealEstateAgent|AccountingService|FoodEstablishment|LodgingBusiness|Corporation/i;

// ---------------------------------------------------------------- audit
function robotsBlocks(txt) {
  // Returns the AI crawlers (and "*") that are fully disallowed.
  const blocked = [];
  let agents = [];
  let inRules = false;
  for (const raw of String(txt || "").split(/\r?\n/)) {
    const line = raw.replace(/#.*/, "").trim();
    if (!line) continue;
    const [k, ...rest] = line.split(":");
    const key = k.trim().toLowerCase();
    const val = rest.join(":").trim();
    if (key === "user-agent") {
      if (inRules) { agents = []; inRules = false; }
      agents.push(val);
    } else if (key === "disallow" || key === "allow") {
      inRules = true;
      if (key === "disallow" && val === "/") blocked.push(...agents);
    }
  }
  return [...new Set(blocked)];
}

export async function auditSeo(crawl) {
  const issues = [];
  const passed = [];
  const add = (level, id, message, weight = 5) => (level === "ok" ? passed : issues).push({ level, id, message, weight });
  const pages = crawl.pages || [];
  const home = pages[0];
  const origin = new URL(crawl.finalUrl).origin;
  const a = crawl.audit || {};
  const hs = home?.seo || {};

  // Site files, fetched once each. Robots/sitemap/llms are how search and AI engines find pages.
  const [robots, sitemap, llms] = await Promise.all(
    ["/robots.txt", "/sitemap.xml", "/llms.txt"].map((f) => fetchText(origin + f, 8000, { maxBytes: 500_000 }).catch(() => ({ ok: false }))),
  );
  const robotsOk = robots.ok && /user-agent/i.test(robots.body || "");
  const sitemapInRobots = robotsOk && /^\s*sitemap:/im.test(robots.body);
  const sitemapOk = (sitemap.ok && /<(urlset|sitemapindex)/i.test(sitemap.body || "")) || sitemapInRobots;
  const llmsOk = llms.ok && !/<html/i.test(llms.body || "") && (llms.body || "").trim().length > 20;

  // Indexing basics
  if (!a.https) add("bad", "https", "The site isn't on HTTPS. Google ranks secure sites higher and browsers label this one \"Not secure\".", 12);
  else add("ok", "https", "Served over HTTPS.");
  if (hs.noindex) add("bad", "noindex", "The homepage tells Google not to index it (robots noindex). It can't appear in search at all.", 20);
  const blocked = robotsOk ? robotsBlocks(robots.body) : [];
  if (blocked.includes("*")) add("bad", "robots-block", "robots.txt blocks every search engine from the whole site.", 20);
  const aiBlocked = AI_BOTS.filter((b) => blocked.some((x) => x.toLowerCase() === b.toLowerCase()));
  if (aiBlocked.length) add("warn", "robots-ai", `robots.txt blocks AI search (${aiBlocked.slice(0, 3).join(", ")}${aiBlocked.length > 3 ? "…" : ""}), so ChatGPT, Claude and Perplexity can't recommend them.`, 6);
  if (!robotsOk) add("warn", "robots-missing", "No robots.txt file, so crawlers get no sitemap pointer.", 3);
  else if (!blocked.length) add("ok", "robots", "robots.txt lets search engines in.");
  if (!sitemapOk) add("warn", "sitemap-missing", "No sitemap.xml, so Google has to discover pages on its own and finds new ones slowly.", 6);
  else add("ok", "sitemap", "Has a sitemap.");
  if (!llmsOk) add("warn", "llms-missing", "No llms.txt: AI assistants get no plain summary of the business to quote.", 2);
  else add("ok", "llms", "Has llms.txt for AI assistants.");

  // Homepage tags
  const title = a.titleTag || home?.title || "";
  if (!title) add("bad", "title-missing", "The homepage has no title tag. That's the blue headline in Google results.", 12);
  else if (title.length < 15) add("warn", "title-short", `The homepage title "${title}" is too short to say what they do or where.`, 6);
  else if (title.length > 65) add("warn", "title-long", `The homepage title is ${title.length} characters; Google cuts it off around 60.`, 3);
  else add("ok", "title", "Homepage title is a good length.");
  const desc = home?.description || "";
  if (!desc) add("bad", "desc-missing", "No meta description, so Google makes up the text under the result.", 8);
  else if (desc.length > 165) add("warn", "desc-long", `Meta description is ${desc.length} characters; it gets cut off after about 160.`, 2);
  else if (desc.length < 50) add("warn", "desc-short", "Meta description is very short.", 3);
  else add("ok", "desc", "Has a meta description.");
  if (!hs.h1Count) add("warn", "h1-missing", "The homepage has no H1 heading telling Google what the page is about.", 5);
  else if (hs.h1Count > 1) add("warn", "h1-many", `The homepage has ${hs.h1Count} H1 headings; one clear one is better.`, 2);
  else add("ok", "h1", "One H1 heading on the homepage.");
  if (!a.mobileViewportTag) add("bad", "mobile", "No mobile viewport tag. Google ranks by the mobile version, and this one likely renders as a shrunken desktop page.", 10);
  else add("ok", "mobile", "Mobile-friendly viewport.");
  if (!hs.canonical) add("warn", "canonical", "No canonical tag, so duplicate URLs (www, trailing slash, tracking links) can split ranking.", 3);
  else add("ok", "canonical", "Has a canonical URL.");
  if (!hs.hasOgTags) add("warn", "og", "No social preview tags: shared links on Facebook, iMessage or LinkedIn show no image or proper title.", 3);
  else add("ok", "og", "Has social preview tags.");

  // Structured data
  const types = new Set(pages.flatMap((p) => p.seo?.schemaTypes || []));
  const hasBiz = [...types].some((t) => LOCAL_TYPES.test(t));
  if (!hasBiz) add("bad", "schema-business", "No business structured data (schema.org LocalBusiness). That's what feeds Google's map pack and knowledge panel: address, hours, phone, reviews.", 10);
  else add("ok", "schema-business", "Has business structured data.");
  if (!types.has("FAQPage")) add("warn", "schema-faq", "No FAQ structured data, which helps answers show in Google and get quoted by AI search.", 3);
  else add("ok", "schema-faq", "Has FAQ structured data.");
  if ((crawl.products?.length || 0) > 0 && !types.has("Product") && !types.has("ProductGroup")) add("warn", "schema-product", "Products have no Product structured data, so they can't show price and stock in Google Shopping.", 6);

  // Site-wide content
  const titles = pages.map((p) => p.title).filter(Boolean);
  const dupes = titles.length - new Set(titles).size;
  if (pages.length > 2 && dupes >= Math.max(2, pages.length * 0.3)) add("warn", "title-dupes", `${dupes} of ${pages.length} pages share a title with another page, so Google can't tell them apart.`, 5);
  const noDesc = pages.filter((p) => !p.description).length;
  if (pages.length > 2 && noDesc / pages.length > 0.5) add("warn", "desc-sitewide", `${noDesc} of ${pages.length} pages have no meta description.`, 3);
  const imgs = pages.reduce((n, p) => n + (p.seo?.imageCount || 0), 0);
  const noAlt = pages.reduce((n, p) => n + (p.seo?.imagesWithoutAlt || 0), 0);
  if (imgs >= 4 && noAlt / imgs > 0.3) add("warn", "alt", `${noAlt} of ${imgs} images have no alt text: invisible to Google Images and screen readers.`, 3);
  else if (imgs) add("ok", "alt", "Images mostly have alt text.");
  const thin = pages.filter((p) => (p.seo?.words || 0) < 150).length;
  if (pages.length > 3 && thin / pages.length > 0.5) add("warn", "thin", `${thin} of ${pages.length} pages have under 150 words; thin pages rarely rank.`, 4);
  if (a.homepageLoadMs > 2500) add("warn", "speed", `The homepage took ${(a.homepageLoadMs / 1000).toFixed(1)} s to respond. Slow pages lose rankings and visitors.`, 5);
  else if (a.homepageLoadMs) add("ok", "speed", "Homepage responds quickly.");
  if (a.copyrightYear && a.copyrightYear < new Date().getFullYear() - 1) add("warn", "stale", `The footer still says ${a.copyrightYear}, which signals an unmaintained site.`, 2);

  const lost = issues.reduce((n, i) => n + (i.level === "bad" ? i.weight : i.weight * 0.6), 0);
  const score = Math.max(0, Math.min(100, Math.round(100 - lost)));
  const order = { bad: 0, warn: 1 };
  issues.sort((x, y) => order[x.level] - order[y.level] || y.weight - x.weight);
  return {
    score,
    grade: score >= 85 ? "Good" : score >= 65 ? "Needs work" : "Poor",
    issues: issues.map(({ weight, ...i }) => i),
    passed: passed.map(({ weight, ...i }) => i),
    pagesChecked: pages.length,
    schemaTypes: [...types],
    checkedAt: new Date().toISOString(),
  };
}

// Once we know where the business is (from the analysis): does the homepage title name the city?
export function applyLocation(audit, crawl, location) {
  const city = String(location || "").split(",")[0].trim();
  const title = crawl?.audit?.titleTag || crawl?.pages?.[0]?.title || "";
  if (!audit || !city || !title || audit.issues.some((i) => i.id === "title-no-city")) return audit;
  if (title.toLowerCase().includes(city.toLowerCase())) return audit;
  audit.issues.push({ level: "warn", id: "title-no-city", message: `The homepage title doesn't mention ${city}, which local searches ("near me", "${city} ...") lean on.` });
  audit.score = Math.max(0, audit.score - 3);
  audit.grade = audit.score >= 85 ? "Good" : audit.score >= 65 ? "Needs work" : "Poor";
  return audit;
}

// One line per issue, for the pitch prompt.
export function seoSummaryLines(audit) {
  if (!audit) return [];
  return [`SEO score of current site: ${audit.score}/100 (${audit.grade})`, ...audit.issues.slice(0, 6).map((i) => `SEO issue: ${i.message}`)];
}

// ---------------------------------------------------------------- kit
const clip = (s, n) => {
  s = String(s || "").replace(/\s+/g, " ").trim();
  if (s.length <= n) return s;
  const cut = s.slice(0, n - 1);
  return `${cut.slice(0, Math.max(cut.lastIndexOf(" "), n - 20)).replace(/[,;:.\s-]+$/, "")}…`;
};

// "123 Main St, Springfield, IL 62701" -> PostalAddress; anything else stays a plain string.
export function parseAddress(addr) {
  const s = String(addr || "").trim();
  if (!s) return undefined;
  const m = s.match(/^(.+?),\s*([^,]+?),\s*([A-Z]{2})\s+(\d{5}(?:-\d{4})?)(?:,?\s*(USA|US|United States))?$/i);
  if (!m) return s;
  return { "@type": "PostalAddress", streetAddress: m[1].trim(), addressLocality: m[2].trim(), addressRegion: m[3].toUpperCase(), postalCode: m[4], addressCountry: "US" };
}

// "Mon-Fri 8am-5pm, Sat 9am-1pm" -> ["Mo-Fr 08:00-17:00", "Sa 09:00-13:00"] when it's that regular; else undefined.
export function parseHours(hours) {
  const DAYS = { mon: "Mo", tue: "Tu", wed: "We", thu: "Th", fri: "Fr", sat: "Sa", sun: "Su" };
  const t = (h, m, ap) => {
    let x = Number(h) % 12;
    if (/p/i.test(ap)) x += 12;
    return `${String(x).padStart(2, "0")}:${String(m || "00").padStart(2, "0")}`;
  };
  const out = [];
  for (const part of String(hours || "").split(/[;,\n]|\s\|\s/)) {
    const m = part.trim().match(/^(mon|tue|wed|thu|fri|sat|sun)[a-z]*\.?(?:\s*(?:-|–|to)\s*(mon|tue|wed|thu|fri|sat|sun)[a-z]*\.?)?:?\s+(\d{1,2})(?::(\d{2}))?\s*(am|pm)\s*(?:-|–|to)\s*(\d{1,2})(?::(\d{2}))?\s*(am|pm)$/i);
    if (!m) continue;
    const d1 = DAYS[m[1].toLowerCase()];
    const d2 = m[2] ? DAYS[m[2].toLowerCase()] : null;
    out.push(`${d1}${d2 ? `-${d2}` : ""} ${t(m[3], m[4], m[5])}-${t(m[6], m[7], m[8])}`);
  }
  return out.length ? out : undefined;
}

const SCHEMA_TYPE = [
  [/dent/i, "Dentist"], [/plumb/i, "Plumber"], [/electric/i, "Electrician"], [/hvac|heating|air condition/i, "HVACBusiness"],
  [/roof/i, "RoofingContractor"], [/law|attorney|legal/i, "LegalService"], [/salon|hair|barber/i, "HairSalon"],
  [/spa|massage/i, "DaySpa"], [/gym|fitness|yoga|pilates/i, "HealthClub"], [/restaurant|cafe|coffee|bakery|bistro|pizza/i, "Restaurant"],
  [/auto|mechanic|car repair/i, "AutoRepair"], [/real estate|realtor/i, "RealEstateAgent"], [/account|bookkeep|tax/i, "AccountingService"],
  [/vet|animal|pet groom/i, "VeterinaryCare"], [/physician|clinic|doctor|medical|chiropract/i, "MedicalBusiness"],
  [/contractor|construction|remodel|landscap/i, "HomeAndConstructionBusiness"],
];

/**
 * @param {{analysis:object, facts?:object, products?:object[], siteUrl:string, updated?:string}} o
 *   siteUrl: where the site will live (their domain), used for canonical, sitemap and schema ids.
 */
export function buildSeoKit({ analysis: A, facts = {}, products = [], siteUrl, updated }) {
  const url = String(siteUrl || "").replace(/\/?$/, "/");
  const c = A.contact || {};
  const city = String(A.location || "").split(",")[0].trim();
  const isStore = products.some((p) => p.price != null);
  const date = (updated || new Date().toISOString()).slice(0, 10);

  // Title: "Name | Industry in City" fits the way people search ("dentist in Springfield").
  const industry = String(A.industry || "").replace(/^(a|an|the)\s+/i, "");
  const niceIndustry = industry ? industry.charAt(0).toUpperCase() + industry.slice(1) : "";
  let title = A.businessName;
  if (niceIndustry && city) title = `${A.businessName} | ${niceIndustry} in ${city}`;
  else if (niceIndustry) title = `${A.businessName} | ${niceIndustry}`;
  if (title.length > 62) title = city ? `${A.businessName} | ${city}` : A.businessName;
  const cta = isStore ? "Shop online" : c.bookingUrl ? "Book online" : c.phone ? `Call ${c.phone}` : "Get in touch";
  const description = clip(`${A.oneLiner}${city && !A.oneLiner.includes(city) ? ` Serving ${A.location}.` : ""} ${cta}.`, 158);
  const image = facts.ogImage || facts.logo || undefined;

  const type = isStore ? "Store" : (SCHEMA_TYPE.find(([re]) => re.test(`${A.industry} ${A.businessName}`))?.[1] || "LocalBusiness");
  const biz = {
    "@type": type,
    "@id": `${url}#business`,
    name: A.businessName,
    description: A.oneLiner,
    url,
    logo: facts.logo || undefined,
    image,
    telephone: c.phone || undefined,
    email: c.email || undefined,
    address: parseAddress(c.address),
    openingHours: parseHours(c.hours) || undefined,
    areaServed: A.location || undefined,
    sameAs: (facts.socials || []).filter((s) => !/google\.com\/maps|g\.page/.test(s)).slice(0, 6),
    hasOfferCatalog: (A.services || []).length ? {
      "@type": "OfferCatalog",
      name: isStore ? "Products and services" : "Services",
      itemListElement: A.services.slice(0, 10).map((s) => ({ "@type": "Offer", itemOffered: { "@type": "Service", name: s.name, description: s.description || undefined } })),
    } : undefined,
  };
  if (!biz.sameAs.length) delete biz.sameAs;
  const graph = [
    biz,
    { "@type": "WebSite", "@id": `${url}#website`, url, name: A.businessName, publisher: { "@id": `${url}#business` }, inLanguage: "en" },
    { "@type": "WebPage", "@id": `${url}#webpage`, url, name: title, description, isPartOf: { "@id": `${url}#website` }, about: { "@id": `${url}#business` }, dateModified: date },
  ];
  const faq = (A.revamp?.faq || []).filter((f) => f.q && f.a);
  if (faq.length) graph.push({ "@type": "FAQPage", "@id": `${url}#faq`, mainEntity: faq.map((f) => ({ "@type": "Question", name: f.q, acceptedAnswer: { "@type": "Answer", text: f.a } })) });
  const shown = products.filter((p) => p.price != null && p.inStock !== false && p.image).slice(0, 8);
  if (shown.length) {
    graph.push({
      "@type": "ItemList",
      name: "Featured products",
      itemListElement: shown.map((p, i) => ({
        "@type": "ListItem",
        position: i + 1,
        item: {
          "@type": "Product",
          name: p.name,
          image: p.image,
          url: p.url,
          brand: p.brand ? { "@type": "Brand", name: p.brand } : undefined,
          offers: { "@type": "Offer", price: String(p.price), priceCurrency: p.currency || "USD", availability: "https://schema.org/InStock", url: p.url },
        },
      })),
    });
  }
  const jsonLd = JSON.stringify({ "@context": "https://schema.org", "@graph": graph }, (k, v) => (v === undefined ? undefined : v));

  const e = (s) => String(s ?? "").replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]);
  const head = [
    `<title>${e(title)}</title>`,
    `<meta name="description" content="${e(description)}">`,
    `<link rel="canonical" href="${e(url)}">`,
    `<meta name="robots" content="index, follow, max-image-preview:large">`,
    `<meta property="og:type" content="website">`,
    `<meta property="og:url" content="${e(url)}">`,
    `<meta property="og:site_name" content="${e(A.businessName)}">`,
    `<meta property="og:title" content="${e(title)}">`,
    `<meta property="og:description" content="${e(description)}">`,
    image ? `<meta property="og:image" content="${e(image)}">` : "",
    image ? `<meta property="og:image:alt" content="${e(A.businessName)}">` : "",
    `<meta name="twitter:card" content="${image ? "summary_large_image" : "summary"}">`,
    `<meta name="twitter:title" content="${e(title)}">`,
    `<meta name="twitter:description" content="${e(description)}">`,
    image ? `<meta name="twitter:image" content="${e(image)}">` : "",
  ].filter(Boolean).join("\n");
  const schemaTag = `<script type="application/ld+json">${jsonLd.replace(/</g, "\\u003c")}</script>`;

  const robotsTxt = [
    "User-agent: *",
    "Allow: /",
    "",
    "# AI search and answer engines are welcome to read, cite and recommend this business.",
    ...AI_BOTS.flatMap((b) => [`User-agent: ${b}`, "Allow: /", ""]),
    `Sitemap: ${url}sitemap.xml`,
    "",
  ].join("\n");

  const sitemapXml = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
<url><loc>${e(url)}</loc><lastmod>${date}</lastmod></url>
</urlset>
`;

  const llmsTxt = [
    `# ${A.businessName}`,
    "",
    `> ${A.oneLiner}`,
    "",
    A.summaryForChatbot || "",
    "",
    (A.services || []).length ? "## Services" : "",
    ...(A.services || []).map((s) => `- ${s.name}${s.description ? `: ${s.description}` : ""}`),
    shown.length ? "\n## Popular products" : "",
    ...shown.map((p) => `- [${p.name}](${p.url}): ${formatPrice(p.price, p.currency)}`),
    "",
    "## Contact",
    c.phone && `- Phone: ${c.phone}`,
    c.email && `- Email: ${c.email}`,
    c.address && `- Address: ${c.address}`,
    c.hours && `- Hours: ${c.hours}`,
    c.bookingUrl && `- Book online: ${c.bookingUrl}`,
    A.location && `- Area served: ${A.location}`,
    `- Website: ${url}`,
    faq.length ? "\n## Common questions" : "",
    ...faq.flatMap((f) => [`### ${f.q}`, f.a, ""]),
  ].filter((l) => l !== false && l != null).join("\n").replace(/\n{3,}/g, "\n\n").trim() + "\n";

  return { url, title, description, head, jsonLd, schemaTag, robotsTxt, sitemapXml, llmsTxt, schemaType: type };
}
