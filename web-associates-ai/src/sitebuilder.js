// Renders the free "revamped website" for a prospect from the analysis.
// Output is a single self-contained HTML page with the AI chatbot installed.
import { AGENCY, OFFER } from "./offer.js";
import { formatPrice } from "./catalog.js";
import { buildSeoKit } from "./seo.js";

const esc = (s) =>
  String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

function hexToRgb(hex) {
  const m = /^#?([0-9a-f]{6})$/i.exec(hex || "");
  if (!m) return [36, 87, 255];
  const n = parseInt(m[1], 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
}
function luminance([r, g, b]) {
  const c = [r, g, b].map((v) => {
    v /= 255;
    return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
}
// Darken a brand color until white text on it passes WCAG AA.
export function accessibleBrand(hex) {
  let [r, g, b] = hexToRgb(hex);
  for (let i = 0; i < 20 && (1.05 / (luminance([r, g, b]) + 0.05)) < 4.5; i++) {
    r = Math.round(r * 0.88);
    g = Math.round(g * 0.88);
    b = Math.round(b * 0.88);
  }
  return `#${[r, g, b].map((v) => v.toString(16).padStart(2, "0")).join("")}`;
}

const ICONS = ["✦", "◆", "●", "▲", "■", "★", "✚", "◉"];

// "2175550142" or "+1 217-555-0142" → "(217) 555-0142"; other formats are left as written.
function prettyPhone(p) {
  const d = String(p || "").replace(/\D/g, "");
  const us = d.length === 11 && d[0] === "1" ? d.slice(1) : d;
  return us.length === 10 ? `(${us.slice(0, 3)}) ${us.slice(3, 6)}-${us.slice(6)}` : String(p || "");
}

// siteUrl: the address the site will live at (their domain), used for canonical/schema.
// preview: served from our server as a preview, so it must stay out of search results.
// The offer section on previews: the prospect picks a plan and tells us to put the site live.
function claimSection({ A, prospectId, baseUrl }) {
  const plans = [OFFER.free, ...OFFER.tiers];
  const card = (p, i) => `<label class="plan"><input type="radio" name="plan" value="${esc(p.id)}"${i === 1 ? " checked" : ""}>
    ${i === 1 ? `<span class="tag">Most popular</span>` : ""}<b>${esc(p.name)}</b><div class="pr">${esc(p.price)}</div>
    <ul>${p.includes.map((x) => `<li>${esc(x)}</li>`).join("")}</ul></label>`;
  return `<section id="claim" class="claim"><div class="wrap">
  <span class="eyebrow" style="color:#9ec1ff">Your new website</span>
  <h2>Keep this site. It's free.</h2>
  <p class="sub">${esc(OFFER.hook)} Pick what you'd like and we'll put it live on your domain. Add the AI assistant now or any time later.</p>
  <form id="claim-form" novalidate>
    <div class="plans">${plans.map(card).join("")}</div>
    <div class="fields">
      <input type="text" name="name" placeholder="Your name" autocomplete="name" required maxlength="120">
      <input type="email" name="email" placeholder="Email" autocomplete="email" maxlength="200">
      <input type="tel" name="phone" placeholder="Phone" autocomplete="tel" maxlength="40">
    </div>
    <textarea name="note" maxlength="1000" placeholder="Anything to change before it goes live? (optional)"></textarea>
    <button class="btn btn-primary" type="submit">Put it live for ${esc(A.businessName)} →</button>
    <div class="err" role="alert"></div>
    <p class="fine">No payment needed for the free site. We'll confirm everything with you before anything goes live.</p>
  </form>
</div></section>
<script>
(function(){var f=document.getElementById('claim-form');if(!f)return;
f.addEventListener('submit',function(e){e.preventDefault();var d=new FormData(f),err=f.querySelector('.err'),b=f.querySelector('button[type=submit]');
var body={prospectId:${JSON.stringify(prospectId)},plan:d.get('plan'),name:d.get('name'),email:d.get('email'),phone:d.get('phone'),note:d.get('note')};
if(!String(body.name||'').trim()||!(String(body.email||'').trim()||String(body.phone||'').trim())){err.textContent='Please add your name and an email or phone.';return}
b.disabled=true;err.textContent='';
fetch(${JSON.stringify(`${baseUrl}/api/claim`)},{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(body)})
.then(function(r){return r.json().then(function(j){if(!r.ok)throw new Error(j.error||'Something went wrong');return j})})
.then(function(j){var box=document.createElement('div');box.className='done';
box.innerHTML='<h3 style="margin:0 0 6px;font-size:22px">Thank you! We\u2019ll be in touch within one business day.</h3><p class="sub">We\u2019ll confirm the details and put your new site live.</p>';
if(j.payLink){var a=document.createElement('a');a.className='btn btn-primary';a.href=j.payLink;a.target='_blank';a.rel='noopener';a.textContent='Start '+j.planName+' now \u2192';box.appendChild(a)}
f.replaceWith(box)})
.catch(function(x){err.textContent=x.message;b.disabled=false})})})();
</script>`;
}

export function renderSite({ analysis, facts, botId, baseUrl, prospectId, products = [], siteUrl, preview = true }) {
  const A = analysis;
  const brand = accessibleBrand(A.revamp.brandColorHex);
  const [r, g, b] = hexToRgb(brand);
  const c = { ...(A.contact || {}) };
  if (c.phone) c.phone = prettyPhone(c.phone);
  const phoneHref = c.phone ? `tel:${c.phone.replace(/[^\d+]/g, "")}` : "";
  // Stores send the main button to their products; service businesses to booking, then phone.
  const isStore = products.some((p) => p.inStock !== false && p.image && p.price != null);
  const ctaHref = isStore ? "#shop" : c.bookingUrl || phoneHref || "#contact";
  const logo = facts?.logo;
  const year = new Date().getFullYear();
  const kit = buildSeoKit({ analysis: A, facts, products, siteUrl: siteUrl || `${baseUrl}/preview/${prospectId}` });
  // A preview on our domain would compete with their real site in Google: keep it out of the index.
  const seoHead = preview ? kit.head.replace(/<meta name="robots"[^>]*>/, '<meta name="robots" content="noindex, nofollow">') : kit.head;

  const services = (A.services || []).slice(0, 8).map(
    (s, i) => `<article class="card reveal">
      <div class="ico" aria-hidden="true">${ICONS[i % ICONS.length]}</div>
      <h3>${esc(s.name)}</h3>
      ${s.description ? `<p>${esc(s.description)}</p>` : ""}
    </article>`,
  ).join("");

  const diffs = (A.differentiators || []).slice(0, 5).map((d) => `<li class="reveal"><span aria-hidden="true">✓</span>${esc(d)}</li>`).join("");

  const faq = (A.revamp.faq || []).slice(0, 6).map(
    (f) => `<details class="reveal"><summary>${esc(f.q)}</summary><p>${esc(f.a)}</p></details>`,
  ).join("");

  // Online stores: show their real products (in stock, with photos), sale items first.
  const featured = products
    .filter((p) => p.inStock !== false && p.image && p.price != null)
    .sort((a, b) => Boolean(b.compareAt) - Boolean(a.compareAt))
    .slice(0, 8);
  const shopCards = featured.map(
    (p) => `<a class="prod reveal" href="${esc(p.url)}" target="_blank" rel="noopener">
      <span class="pimg"><img src="${esc(p.image)}" alt="${esc(p.name)}" loading="lazy">${p.compareAt ? `<span class="sale">Sale</span>` : ""}</span>
      <span class="pname">${esc(p.name)}</span>
      <span class="pprice">${esc(formatPrice(p.price, p.currency))}${p.compareAt ? ` <s>${esc(formatPrice(p.compareAt, p.currency))}</s>` : ""}</span>
    </a>`,
  ).join("");

  const contactRows = [
    c.phone && `<a class="contact-row" href="${esc(phoneHref)}"><span>Call</span><strong>${esc(c.phone)}</strong></a>`,
    c.email && `<a class="contact-row" href="mailto:${esc(c.email)}"><span>Email</span><strong>${esc(c.email)}</strong></a>`,
    c.address && `<div class="contact-row"><span>Visit</span><strong>${esc(c.address)}</strong></div>`,
    c.hours && `<div class="contact-row"><span>Hours</span><strong>${esc(c.hours)}</strong></div>`,
  ].filter(Boolean).join("");

  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
${seoHead}
<meta name="theme-color" content="${brand}">
${kit.schemaTag}
<style>
:root{--brand:${brand};--brand-rgb:${r},${g},${b};--ink:#0d1321;--muted:#5b6475;--bg:#ffffff;--soft:#f5f7fb;--line:#e6e9f0;--radius:18px}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;color:var(--ink);background:var(--bg);line-height:1.6;-webkit-font-smoothing:antialiased}
a{color:inherit}
.wrap{max-width:1140px;margin:0 auto;padding:0 24px}
.preview-bar{background:#0d1321;color:#fff;font-size:14px;text-align:center;padding:10px 16px}
.preview-bar a{color:#9ec1ff}
header{position:sticky;top:0;z-index:20;background:rgba(255,255,255,.86);backdrop-filter:saturate(180%) blur(14px);border-bottom:1px solid var(--line)}
.nav{display:flex;align-items:center;justify-content:space-between;height:68px;gap:16px}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;font-size:18px;text-decoration:none;letter-spacing:-.01em}
.brand img{height:36px;width:auto;max-width:160px;object-fit:contain}
.brand .dot{width:34px;height:34px;border-radius:10px;background:var(--brand);color:#fff;display:grid;place-items:center;font-size:16px}
.nav nav{display:flex;gap:26px;font-size:15px;color:var(--muted)}
.nav nav a{text-decoration:none}.nav nav a:hover{color:var(--ink)}
.btn{display:inline-flex;align-items:center;gap:8px;padding:12px 20px;border-radius:999px;font-weight:650;text-decoration:none;border:0;cursor:pointer;font-size:15px;transition:transform .15s ease,box-shadow .15s ease}
.btn-primary{background:var(--brand);color:#fff;box-shadow:0 8px 24px rgba(var(--brand-rgb),.28)}
.btn-primary:hover{transform:translateY(-1px);box-shadow:0 12px 28px rgba(var(--brand-rgb),.35)}
.btn-ghost{background:#fff;color:var(--ink);border:1px solid var(--line)}
.hero{position:relative;overflow:hidden;padding:96px 0 84px;background:radial-gradient(1200px 500px at 85% -10%,rgba(var(--brand-rgb),.16),transparent 60%),radial-gradient(800px 400px at -10% 110%,rgba(var(--brand-rgb),.10),transparent 60%),var(--soft)}
.eyebrow{display:inline-flex;gap:8px;align-items:center;font-size:13px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:var(--brand);background:rgba(var(--brand-rgb),.09);padding:6px 12px;border-radius:999px}
.hero h1{font-size:clamp(36px,6vw,64px);line-height:1.05;letter-spacing:-.03em;margin:18px 0 16px;max-width:15ch}
.hero p.lead{font-size:clamp(17px,2vw,20px);color:var(--muted);max-width:56ch;margin:0 0 30px}
.hero .ctas{display:flex;gap:12px;flex-wrap:wrap}
.trust{display:flex;gap:22px;flex-wrap:wrap;margin-top:34px;font-size:14px;color:var(--muted)}
.trust b{color:var(--ink)}
section{padding:84px 0}
.prods{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:18px}
.prod{display:flex;flex-direction:column;gap:8px;text-decoration:none;color:inherit;background:#fff;border:1px solid rgba(15,23,42,.08);border-radius:18px;padding:12px;transition:transform .2s ease,box-shadow .2s ease}
.prod:hover{transform:translateY(-3px);box-shadow:0 14px 30px rgba(15,23,42,.08)}
.pimg{position:relative;aspect-ratio:1/1;border-radius:12px;overflow:hidden;background:#f1f3f6}
.pimg img{width:100%;height:100%;object-fit:cover;display:block}
.sale{position:absolute;top:10px;left:10px;background:#dc2626;color:#fff;font-size:12px;font-weight:700;padding:3px 9px;border-radius:999px}
.pname{font-weight:650;line-height:1.3}.pprice{font-weight:700}.pprice s{color:var(--muted);font-weight:500;margin-left:6px}
.section-head{max-width:640px;margin-bottom:40px}
.section-head h2{font-size:clamp(28px,4vw,40px);letter-spacing:-.02em;line-height:1.15;margin:10px 0}
.section-head p{color:var(--muted);margin:0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:18px}
.card{background:#fff;border:1px solid var(--line);border-radius:var(--radius);padding:26px;transition:transform .2s ease,box-shadow .2s ease,border-color .2s}
.card:hover{transform:translateY(-3px);box-shadow:0 18px 40px rgba(13,19,33,.08);border-color:rgba(var(--brand-rgb),.35)}
.card h3{margin:14px 0 6px;font-size:18px}.card p{margin:0;color:var(--muted);font-size:15px}
.ico{width:44px;height:44px;border-radius:12px;display:grid;place-items:center;background:rgba(var(--brand-rgb),.1);color:var(--brand);font-size:18px}
.split{display:grid;grid-template-columns:1.1fr .9fr;gap:56px;align-items:start}
.checks{list-style:none;padding:0;margin:0;display:grid;gap:14px}
.checks li{display:flex;gap:12px;align-items:flex-start;background:#fff;border:1px solid var(--line);padding:16px 18px;border-radius:14px}
.checks span{flex:none;width:24px;height:24px;border-radius:50%;background:var(--brand);color:#fff;display:grid;place-items:center;font-size:13px;margin-top:1px}
.soft{background:var(--soft)}
details{background:#fff;border:1px solid var(--line);border-radius:14px;padding:4px 20px;margin-bottom:12px}
summary{cursor:pointer;font-weight:650;padding:14px 0;list-style:none;display:flex;justify-content:space-between;gap:16px}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";color:var(--brand);font-size:22px;line-height:1}
details[open] summary::after{content:"–"}
details p{margin:0 0 16px;color:var(--muted)}
.cta-band{background:var(--ink);color:#fff;border-radius:28px;padding:56px;display:grid;grid-template-columns:1.3fr 1fr;gap:40px;align-items:center}
.cta-band h2{font-size:clamp(26px,3.6vw,38px);margin:0 0 10px;letter-spacing:-.02em;line-height:1.15}
.cta-band p{color:#b9c0cf;margin:0}
.contact-row{display:flex;justify-content:space-between;gap:16px;padding:14px 0;border-bottom:1px solid rgba(255,255,255,.12);text-decoration:none}
.contact-row span{color:#8f98ab}.contact-row strong{text-align:right}
.ask{margin-top:22px}
footer{padding:40px 0;color:var(--muted);font-size:14px;border-top:1px solid var(--line);margin-top:84px}
footer .wrap{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
.claim{background:#0d1321;color:#fff;padding:80px 0;margin-top:84px;scroll-margin-top:72px}
.claim h2{font-size:clamp(28px,4vw,40px);letter-spacing:-.02em;margin:8px 0 10px}.claim .sub{color:#b8c1d6;max-width:640px;margin:0}
.plans{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:16px;margin:30px 0}
.plan{position:relative;display:block;border:1.5px solid #2a3348;border-radius:var(--radius);padding:22px;cursor:pointer;background:#141b2b;transition:border-color .2s}
.plan:hover{border-color:#4a5672}.plan input{position:absolute;opacity:0}.plan:has(input:checked){border-color:var(--brand);box-shadow:0 0 0 3px rgba(var(--brand-rgb),.35)}
.plan b{display:block;font-size:18px}.plan .pr{font-size:26px;font-weight:800;margin:6px 0 10px}.plan ul{margin:0;padding-left:18px;color:#b8c1d6;font-size:14px}.plan li{margin:4px 0}
.plan .tag{position:absolute;top:-11px;right:16px;background:var(--brand);color:#fff;font-size:12px;font-weight:700;padding:3px 10px;border-radius:999px}
.claim form .fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.claim input[type=text],.claim input[type=email],.claim input[type=tel],.claim textarea{width:100%;padding:13px 14px;border-radius:12px;border:1px solid #2a3348;background:#0f1522;color:#fff;font:inherit;font-size:16px}
.claim textarea{margin-top:12px;min-height:84px;resize:vertical}.claim .btn{margin-top:16px}.claim .fine{color:#8f98ab;font-size:13px;margin-top:10px}
.claim .done{background:#141b2b;border:1px solid #2a3348;border-radius:var(--radius);padding:26px}.claim .err{color:#fca5a5;min-height:20px;margin-top:8px}
.reveal{opacity:0;transform:translateY(14px);transition:opacity .6s ease,transform .6s ease}
.reveal.in{opacity:1;transform:none}
@media (prefers-reduced-motion:reduce){.reveal{opacity:1;transform:none;transition:none}html{scroll-behavior:auto}}
.nav .btn{white-space:nowrap;flex:none}
@media (max-width:480px){.nav .btn{padding:9px 14px;font-size:14px}.brand{font-size:16px}}
@media (max-width:860px){.nav nav{display:none}.split,.cta-band{grid-template-columns:1fr}.cta-band{padding:34px 24px}section{padding:64px 0}.hero{padding:64px 0}}
</style>
</head>
<body>
${preview && prospectId ? `<div class="preview-bar">Free website preview made for ${esc(A.businessName)} by ${esc(AGENCY.name)}. It's yours to keep. <a href="#claim">Claim it free →</a></div>` : ""}
<header><div class="wrap nav">
  <a class="brand" href="#top">${logo ? `<img src="${esc(logo)}" alt="${esc(A.businessName)} logo" onerror="this.replaceWith(Object.assign(document.createElement('span'),{className:'dot',textContent:'${esc(A.businessName.charAt(0))}'}))">` : `<span class="dot" aria-hidden="true">${esc(A.businessName.charAt(0))}</span>`}<span>${esc(A.businessName)}</span></a>
  <nav aria-label="Main">${shopCards ? `<a href="#shop">Shop</a>` : ""}<a href="#services">${shopCards ? "What we offer" : "Services"}</a>${diffs ? `<a href="#why">Why us</a>` : ""}${faq ? `<a href="#faq">FAQ</a>` : ""}<a href="#contact">Contact</a></nav>
  <a class="btn btn-primary" href="${esc(ctaHref)}">${esc(A.revamp.primaryCta)}</a>
</div></header>

<main id="top">
<section class="hero"><div class="wrap">
  <span class="eyebrow">${esc(A.industry)}${A.location ? ` · ${esc(A.location)}` : ""}</span>
  <h1>${esc(A.revamp.heroHeadline)}</h1>
  <p class="lead">${esc(A.revamp.heroSubheadline)}</p>
  <div class="ctas">
    <a class="btn btn-primary" href="${esc(ctaHref)}">${esc(A.revamp.primaryCta)} →</a>
    <button class="btn btn-ghost" type="button" onclick="window.WebAssociatesChat&&WebAssociatesChat.open()">Ask a question</button>
  </div>
  <div class="trust">${c.phone ? `<span>📞 <b>${esc(c.phone)}</b></span>` : ""}${c.hours ? `<span>🕘 ${esc(c.hours)}</span>` : ""}<span>💬 Answers 24/7</span></div>
</div></section>

${shopCards ? `<section id="shop" class="soft"><div class="wrap">
  <div class="section-head reveal"><span class="eyebrow">Shop</span><h2>Popular right now</h2><p>Not sure what you need? Ask our shopping assistant in the corner: it finds the right product and adds it to your cart.</p></div>
  <div class="prods">${shopCards}</div>
</div></section>` : ""}

<section id="services"><div class="wrap">
  <div class="section-head reveal"><span class="eyebrow">What we do</span><h2>Services</h2><p>${esc(A.oneLiner)}</p></div>
  <div class="grid">${services}</div>
</div></section>

<section id="why" class="soft"><div class="wrap split">
  <div class="reveal"><span class="eyebrow">About us</span><h2 style="font-size:clamp(28px,4vw,40px);letter-spacing:-.02em;line-height:1.15;margin:10px 0">Why ${esc(A.businessName)}</h2><p style="color:var(--muted)">${esc(A.revamp.aboutParagraph)}</p></div>
  ${diffs ? `<ul class="checks">${diffs}</ul>` : ""}
</div></section>

${faq ? `<section id="faq"><div class="wrap" style="max-width:820px">
  <div class="section-head reveal"><span class="eyebrow">FAQ</span><h2>Common questions</h2><p>Don't see yours? Ask our assistant: it answers instantly, day or night.</p></div>
  ${faq}
</div></section>` : ""}

<section id="contact"><div class="wrap">
  <div class="cta-band reveal">
    <div><h2>${esc(A.revamp.primaryCta)} today</h2><p>${esc(A.revamp.heroSubheadline)}</p>
      <div class="ask"><a class="btn btn-primary" href="${esc(ctaHref)}">${esc(A.revamp.primaryCta)} →</a></div></div>
    <div>${contactRows || `<button class="btn btn-primary" type="button" onclick="WebAssociatesChat.open()">Message us</button>`}</div>
  </div>
</div></section>
</main>
${preview && prospectId ? claimSection({ A, prospectId, baseUrl }) : ""}
<footer><div class="wrap"><span>© ${year} ${esc(A.businessName)}</span><span>Website by ${esc(AGENCY.name)}</span></div></footer>

<script>
(function(){var els=document.querySelectorAll('.reveal');if(!('IntersectionObserver' in window)){els.forEach(function(e){e.classList.add('in')});return}
var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}})},{threshold:.12});els.forEach(function(e){io.observe(e)})})();
</script>
${botId ? `<script src="${esc(baseUrl)}/widget.js" data-bot="${esc(botId)}" async></script>` : ""}
</body>
</html>`;
}
