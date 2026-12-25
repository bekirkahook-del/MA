/*! Web Associates AI chat widget. Install with:
 *  <script src="https://YOUR-SERVER/widget.js" data-bot="bot_xxx" async></script>
 *  Optional attributes: data-open="true" (open on load), data-position="left".
 *  JS API: WebAssociatesChat.open() / .close() / .toggle() / .send("text")
 */
(function () {
  "use strict";
  if (window.WebAssociatesChat && window.WebAssociatesChat.__loaded) return;

  var script =
    document.currentScript ||
    (function () {
      var s = document.querySelectorAll("script[data-bot]");
      return s[s.length - 1];
    })();
  if (!script) return;
  var BOT = script.getAttribute("data-bot");
  var API = new URL(script.src, location.href).origin;
  var KEY = "wa_chat_" + BOT;
  var reduceMotion = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;

  // ---------------------------------------------------------- state
  var state = load() || { sessionId: uid(), messages: [], open: false, teaserSeen: false, leadDone: false };
  var cfg = null;
  var busy = false;
  var inflight = null; // AbortController of the reply being streamed, so reset can cancel it
  var unread = 0;

  function uid() {
    var a = new Uint8Array(12);
    (window.crypto || window.msCrypto).getRandomValues(a);
    return Array.prototype.map.call(a, function (b) { return b.toString(16).padStart(2, "0"); }).join("");
  }
  function load() {
    try {
      var s = JSON.parse(localStorage.getItem(KEY));
      // Start fresh after 24h of inactivity.
      if (s && Date.now() - (s.updated || 0) < 864e5) return s;
    } catch (e) {}
    return null;
  }
  function save() {
    state.updated = Date.now();
    try { localStorage.setItem(KEY, JSON.stringify(state)); } catch (e) {}
  }

  // ---------------------------------------------------------- helpers
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  // Undo esc(): md() escapes the whole message first, so URLs inside it arrive as entities.
  function unesc(s) {
    return String(s).replace(/&(amp|lt|gt|quot|#39);/g, function (_, e) {
      return { amp: "&", lt: "<", gt: ">", quot: '"', "#39": "'" }[e];
    });
  }
  function safeHref(u) {
    try {
      var x = new URL(u, location.href);
      return /^(https?:|mailto:|tel:)$/.test(x.protocol) ? x.href : "#";
    } catch (e) { return "#"; }
  }
  // Minimal, safe markdown: escape first, then format.
  function md(src) {
    var lines = esc(src).split("\n");
    var html = "";
    var list = null;
    function inline(t) {
      // Links are swapped for placeholders first so bold/italic formatting can't break their URLs.
      var links = [];
      function hold(html) { links.push(html); return "\u0000" + (links.length - 1) + "\u0000"; }
      t = t
        .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, function (_, text, href) {
          return hold('<a href="' + esc(safeHref(unesc(href))) + '" target="_blank" rel="noopener">' + text + "</a>");
        })
        .replace(/(^|[\s(])(https?:\/\/[^\s<)]+)/g, function (_, pre, href) {
          var clean = href.replace(/[.,;:!?]+$/, "");
          var tail = href.slice(clean.length);
          return pre + hold('<a href="' + esc(safeHref(unesc(clean))) + '" target="_blank" rel="noopener">' + clean.replace(/^https?:\/\/(www\.)?/, "").replace(/\/$/, "") + "</a>") + tail;
        })
        .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
        .replace(/(^|[^*\w])[*_]([^*_\n]+)[*_](?=[^*\w]|$)/g, "$1<em>$2</em>")
        .replace(/`([^`]+)`/g, "<code>$1</code>");
      return t.replace(/\u0000(\d+)\u0000/g, function (_, i) { return links[+i]; });
    }
    for (var i = 0; i < lines.length; i++) {
      var l = lines[i];
      var ul = l.match(/^\s*[-•*]\s+(.*)/);
      var ol = l.match(/^\s*\d+[.)]\s+(.*)/);
      if (ul || ol) {
        var type = ul ? "ul" : "ol";
        if (list !== type) { if (list) html += "</" + list + ">"; html += "<" + type + ">"; list = type; }
        html += "<li>" + inline((ul || ol)[1]) + "</li>";
        continue;
      }
      if (list) { html += "</" + list + ">"; list = null; }
      if (/^#{1,6}\s/.test(l)) { html += "<p><strong>" + inline(l.replace(/^#+\s/, "")) + "</strong></p>"; continue; }
      if (l.trim() === "") continue;
      html += "<p>" + inline(l) + "</p>";
    }
    if (list) html += "</" + list + ">";
    return html;
  }
  function hexRgb(h) {
    var m = /^#?([0-9a-f]{6})$/i.exec(h || "");
    var n = m ? parseInt(m[1], 16) : 0x2457ff;
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255].join(",");
  }
  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }
  function fmtPrice(n, cur) {
    if (n == null || isNaN(n)) return "";
    try {
      return new Intl.NumberFormat(undefined, { style: "currency", currency: cur || "USD", maximumFractionDigits: n % 1 ? 2 : 0 }).format(n);
    } catch (e) { return String(n); }
  }

  // ---------------------------------------------------------- shopping
  // On the store's own site the widget can put items straight into the visitor's real cart.
  function sameStore() {
    return !!(cfg && cfg.shop && cfg.shop.origin && cfg.shop.origin === location.origin && /^(shopify|woocommerce)$/.test(cfg.shop.platform));
  }
  function track(type, extra) {
    var b = { botId: BOT, sessionId: state.sessionId, type: type };
    for (var k in extra) b[k] = extra[k];
    post("/api/event", b).catch(function () {});
  }
  function refreshThemeCart(j) {
    try {
      // Most Shopify themes and WooCommerce listen for one of these to update their cart icon.
      document.dispatchEvent(new CustomEvent("cart:refresh", { bubbles: true }));
      document.documentElement.dispatchEvent(new CustomEvent("cart:refresh", { bubbles: true }));
      window.dispatchEvent(new CustomEvent("wa:added-to-cart", { detail: j || {} }));
      if (window.jQuery) {
        if (j && j.fragments) window.jQuery(document.body).trigger("added_to_cart", [j.fragments, j.cart_hash]);
        else window.jQuery(document.body).trigger("wc_fragment_refresh");
      }
    } catch (e) {}
  }
  function jsonOrEmpty(r) { return r.json().catch(function () { return {}; }); }
  function addToCart(p, variantId) {
    var o = cfg.shop.origin;
    if (cfg.shop.platform === "shopify") {
      return fetch(o + "/cart/add.js", {
        method: "POST",
        credentials: "same-origin",
        headers: { "content-type": "application/json", accept: "application/json" },
        body: JSON.stringify({ items: [{ id: Number(variantId) || variantId, quantity: 1 }] }),
      }).then(function (r) {
        return jsonOrEmpty(r).then(function (j) {
          if (!r.ok) throw new Error(j.description || j.message || "Couldn't add that to the cart.");
          refreshThemeCart(j);
          return j;
        });
      });
    }
    return fetch(o + "/?wc-ajax=add_to_cart", {
      method: "POST",
      credentials: "same-origin",
      headers: { "content-type": "application/x-www-form-urlencoded" },
      body: "product_id=" + encodeURIComponent(p.cart.productId) + "&quantity=1",
    }).then(function (r) {
      return jsonOrEmpty(r).then(function (j) {
        if (!r.ok || j.error) throw new Error("Couldn't add that to the cart. Please pick options on the product page.");
        refreshThemeCart(j);
        return j;
      });
    });
  }
  // Off the store's site (our preview pages), add-to-cart opens the store in a new tab instead.
  function addUrl(p, variantId) {
    var o;
    try { o = new URL(p.url).origin; } catch (e) { return p.url; }
    if (p.cart && p.cart.platform === "shopify") return o + "/cart/add?id=" + encodeURIComponent(variantId) + "&quantity=1";
    if (p.cart && p.cart.platform === "woocommerce") return o + "/?add-to-cart=" + encodeURIComponent(p.cart.productId);
    return p.url;
  }
  // What's already in the visitor's cart, so the assistant can suggest the right add-on. Never waits long.
  function readCart() {
    if (!sameStore()) return Promise.resolve(null);
    var shopify = cfg.shop.platform === "shopify";
    var url = cfg.shop.origin + (shopify ? "/cart.js" : "/wp-json/wc/store/v1/cart");
    var timeout = new Promise(function (r) { setTimeout(function () { r(null); }, 700); });
    var get = fetch(url, { credentials: "same-origin", headers: { accept: "application/json" } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) {
        if (!j || !j.items) return null;
        return j.items.slice(0, 20).map(function (i) {
          if (shopify) return { title: i.title, quantity: i.quantity, price: i.price / 100, currency: j.currency };
          var pr = i.prices || {};
          return { title: i.name, quantity: i.quantity, price: pr.price != null ? Number(pr.price) / Math.pow(10, pr.currency_minor_unit || 2) : null, currency: pr.currency_code };
        });
      })
      .catch(function () { return null; });
    return Promise.race([get, timeout]);
  }

  function productsView(list) {
    var box = el("div", "prods" + (list.length === 1 ? " one" : ""));
    list.forEach(function (p) { box.appendChild(productCardEl(p)); });
    return box;
  }

  function productCardEl(p) {
    var c = el("div", "pc");
    var variants = p.variants || [];
    var firstOk = 0;
    for (var i = 0; i < variants.length; i++) if (variants[i].inStock !== false) { firstOk = i; break; }
    var sale = p.compareAt && p.price != null && p.compareAt > p.price;
    var tag = p.inStock === false ? '<span class="tag out">Sold out</span>' : sale ? '<span class="tag">Save ' + Math.round((1 - p.price / p.compareAt) * 100) + "%</span>" : "";
    var href = esc(safeHref(p.url));
    var opts = variants.length > 1
      ? '<select aria-label="Choose an option for ' + esc(p.name) + '">' + variants.map(function (v, k) {
          return "<option value=\"" + k + "\"" + (k === firstOk ? " selected" : "") + (v.inStock === false ? " disabled" : "") + ">" + esc(v.title) + (v.price != null && v.price !== p.price ? " · " + esc(fmtPrice(v.price, p.currency)) : "") + (v.inStock === false ? " (sold out)" : "") + "</option>";
        }).join("") + "</select>"
      : "";
    var canAdd = p.inStock !== false && p.cart;
    var btn = canAdd
      ? '<button class="add" type="button">Add to cart</button>'
      : '<a class="add ghost" href="' + href + '" target="_blank" rel="noopener" data-k="open">' + (p.inStock === false ? "View item" : p.hasOptions ? "Choose options" : "View item") + " →</a>";
    c.innerHTML =
      '<a class="im" href="' + href + '" target="_blank" rel="noopener" data-k="open" tabindex="-1">' +
        (p.image ? '<img src="' + esc(safeHref(p.image)) + '" alt="" loading="lazy">' : "") + tag + "</a>" +
      '<div class="bd">' +
        (p.brand && cfg.businessName && p.brand.toLowerCase() !== cfg.businessName.toLowerCase() ? '<div class="br">' + esc(p.brand) + "</div>" : "") +
        '<a class="nm" href="' + href + '" target="_blank" rel="noopener" data-k="open">' + esc(p.name) + "</a>" +
        '<div class="pr"></div>' + opts + '<div class="msg" role="alert"></div>' + btn +
      "</div>";
    var prEl = c.querySelector(".pr");
    var sel = c.querySelector("select");
    var add = c.querySelector("button.add");
    var msgEl = c.querySelector(".msg");
    function current() { return sel ? variants[+sel.value] : variants[firstOk] || null; }
    function showPrice() {
      var v = current();
      var price = v && v.price != null ? v.price : p.price;
      prEl.innerHTML = price != null ? esc(fmtPrice(price, p.currency)) + (sale && (!v || v.price == null || v.price === p.price) ? "<s>" + esc(fmtPrice(p.compareAt, p.currency)) + "</s>" : "") : "";
    }
    showPrice();
    if (sel) sel.addEventListener("change", function () { showPrice(); msgEl.textContent = ""; });
    c.addEventListener("click", function (e) {
      if (e.target.closest("[data-k='open']")) track("product_click", { productId: p.id });
    });
    if (add) add.addEventListener("click", function () {
      var v = current();
      var variantId = (v && v.id) || (p.cart && p.cart.variantId) || "";
      if (v && v.inStock === false) { msgEl.textContent = "That option is sold out."; return; }
      msgEl.textContent = "";
      var label = p.name + (v && v.title ? " (" + v.title + ")" : "");
      if (!sameStore()) {
        window.open(addUrl(p, variantId), "_blank", "noopener");
        track("add_to_cart", { productId: p.id, variantId: variantId });
        return;
      }
      add.disabled = true;
      add.textContent = "Adding…";
      addToCart(p, variantId).then(function () {
        add.textContent = "Added ✓";
        add.classList.add("done");
        setTimeout(function () { add.disabled = false; add.textContent = "Add another"; add.classList.remove("done"); }, 2500);
        track("add_to_cart", { productId: p.id, variantId: variantId });
        var note = { role: "cart", text: "Added " + label + " to your cart." };
        state.messages.push(note);
        save();
        showCartBar(note.text);
      }).catch(function (err) {
        add.disabled = false;
        add.textContent = "Add to cart";
        msgEl.textContent = (err && err.message) || "Couldn't add that. Please try on the product page.";
      });
    });
    return c;
  }

  function cartBarEl(text) {
    var bar = el("div", "cartbar", "<span>✓ " + esc(text) + "</span>" +
      (cfg.shop && cfg.shop.checkoutUrl ? '<a href="' + esc(safeHref(cfg.shop.checkoutUrl)) + '">Checkout →</a>' : ""));
    var a = bar.querySelector("a");
    if (a) a.addEventListener("click", function () { track("checkout_click", {}); });
    return bar;
  }
  function showCartBar(text) {
    var old = log.querySelectorAll(".cartbar");
    for (var i = 0; i < old.length; i++) old[i].remove();
    log.appendChild(cartBarEl(text));
    scroll();
  }

  // ---------------------------------------------------------- styles
  var CSS = "\
:host{all:initial}\
*{box-sizing:border-box;font-family:ui-sans-serif,system-ui,-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif}\
.wa{--b:var(--brand,#2457ff);--brgb:var(--brand-rgb,36,87,255);--bg:#fff;--fg:#0d1321;--mut:#667085;--line:#eaecf0;--bot:#f2f4f7;--sh:0 24px 64px rgba(16,24,40,.18),0 4px 12px rgba(16,24,40,.08);position:fixed;bottom:20px;z-index:2147483000;color:var(--fg);font-size:15px;line-height:1.5}\
.wa.right{right:20px}.wa.left{left:20px}\
@media (prefers-color-scheme:dark){.wa{--bg:#111827;--fg:#f3f4f6;--mut:#9ca3af;--line:#1f2937;--bot:#1f2937}}\
.launch{width:60px;height:60px;border-radius:50%;border:0;cursor:pointer;background:var(--b);color:#fff;display:grid;place-items:center;box-shadow:0 10px 30px rgba(var(--brgb),.45);transition:transform .2s ease;position:relative}\
.launch:hover{transform:scale(1.06)}.launch:focus-visible{outline:3px solid rgba(var(--brgb),.45);outline-offset:3px}\
.launch svg{width:28px;height:28px;transition:transform .25s ease,opacity .2s}\
.launch .x{position:absolute;opacity:0;transform:rotate(-90deg)}\
.open .launch .chat{opacity:0;transform:rotate(90deg)}.open .launch .x{opacity:1;transform:none}\
.badge{position:absolute;top:-2px;right:-2px;min-width:20px;height:20px;padding:0 6px;border-radius:10px;background:#ef4444;color:#fff;font-size:12px;font-weight:700;display:none;align-items:center;justify-content:center;border:2px solid #fff}\
.teaser{position:absolute;bottom:74px;width:max-content;max-width:280px;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:16px;padding:12px 34px 12px 14px;box-shadow:var(--sh);font-size:14px;cursor:pointer;animation:pop .35s ease both}\
.right .teaser{right:0}.left .teaser{left:0}\
.teaser b{display:block;font-size:13px;color:var(--mut);font-weight:600;margin-bottom:2px}\
.teaser .tx{position:absolute;top:6px;right:8px;border:0;background:none;color:var(--mut);cursor:pointer;font-size:18px;line-height:1;padding:4px}\
.panel{position:absolute;bottom:76px;width:390px;max-width:calc(100vw - 32px);height:min(640px,calc(100vh - 110px));background:var(--bg);border-radius:22px;box-shadow:var(--sh);border:1px solid var(--line);display:flex;flex-direction:column;overflow:hidden;opacity:0;transform:translateY(12px) scale(.98);pointer-events:none;transition:opacity .2s ease,transform .22s ease;transform-origin:bottom right}\
.right .panel{right:0}.left .panel{left:0;transform-origin:bottom left}\
.open .panel{opacity:1;transform:none;pointer-events:auto}\
.head{background:var(--b);background:linear-gradient(135deg,var(--b),rgba(var(--brgb),.82));color:#fff;padding:16px 16px 18px;display:flex;align-items:center;gap:12px}\
.av{width:40px;height:40px;border-radius:50%;background:rgba(255,255,255,.2);display:grid;place-items:center;font-weight:700;font-size:16px;flex:none;position:relative;overflow:hidden}\
.av img{width:100%;height:100%;object-fit:cover}\
.av::after{content:'';position:absolute;bottom:1px;right:1px;width:10px;height:10px;border-radius:50%;background:#22c55e;border:2px solid #fff}\
.ht{flex:1;min-width:0}.ht b{display:block;font-size:16px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.ht span{font-size:12.5px;opacity:.9}\
.hb{background:rgba(255,255,255,.16);border:0;color:#fff;width:34px;height:34px;border-radius:10px;cursor:pointer;display:grid;place-items:center}\
.hb:hover{background:rgba(255,255,255,.26)}.hb svg{width:18px;height:18px}\
.actions{display:flex;gap:8px;padding:10px 14px;border-bottom:1px solid var(--line);overflow-x:auto}\
.act{flex:none;display:inline-flex;align-items:center;gap:6px;font-size:13px;font-weight:600;padding:7px 12px;border-radius:999px;border:1px solid var(--line);background:var(--bg);color:var(--fg);text-decoration:none;cursor:pointer}\
.act:hover{border-color:var(--b);color:var(--b)}\
.log{flex:1;overflow-y:auto;padding:18px 14px 8px;display:flex;flex-direction:column;gap:10px;scroll-behavior:smooth;overscroll-behavior:contain}\
.row{display:flex;gap:8px;align-items:flex-end;max-width:100%}.row.me{justify-content:flex-end}\
.bub{max-width:84%;padding:10px 14px;border-radius:18px;word-wrap:break-word;overflow-wrap:anywhere;animation:pop .25s ease both}\
.bot .bub{background:var(--bot);border-bottom-left-radius:6px}\
.me .bub{background:var(--b);color:#fff;border-bottom-right-radius:6px}\
.bub p{margin:0 0 6px}.bub p:last-child{margin:0}.bub ul,.bub ol{margin:4px 0 6px;padding-left:20px}.bub li{margin:2px 0}\
.bub a{color:var(--b);font-weight:600}.me .bub a{color:#fff}\
.bub code{background:rgba(0,0,0,.06);padding:1px 5px;border-radius:5px;font-size:13px}\
.meta{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin:4px 0 0 2px}\
.src{font-size:12px;color:var(--mut);text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:2px 9px;max-width:200px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\
.src:hover{color:var(--b);border-color:var(--b)}\
.fb{border:0;background:none;color:var(--mut);cursor:pointer;font-size:14px;padding:2px 4px;border-radius:6px;opacity:.7}\
.fb:hover,.fb.on{opacity:1;color:var(--b)}\
.typing{display:inline-flex;gap:4px;padding:14px 16px}\
.typing i{width:7px;height:7px;border-radius:50%;background:var(--mut);opacity:.5;animation:blink 1.2s infinite}\
.typing i:nth-child(2){animation-delay:.15s}.typing i:nth-child(3){animation-delay:.3s}\
.chips{display:flex;flex-wrap:wrap;gap:8px;padding:2px 0 6px}\
.chip{border:1px solid rgba(var(--brgb),.35);background:rgba(var(--brgb),.06);color:var(--b);border-radius:999px;padding:7px 13px;font-size:13.5px;cursor:pointer;font-weight:600;text-align:left}\
.chip:hover{background:rgba(var(--brgb),.12)}\
.card{border:1px solid var(--line);border-radius:16px;padding:14px;background:var(--bg);display:grid;gap:8px;animation:pop .25s ease both}\
.card b{font-size:14px}.card input,.card textarea{width:100%;border:1px solid var(--line);border-radius:10px;padding:9px 11px;font-size:14px;background:var(--bg);color:var(--fg);resize:vertical}\
.card input:focus,.card textarea:focus{outline:2px solid rgba(var(--brgb),.35);border-color:var(--b)}\
.card .go{background:var(--b);color:#fff;border:0;border-radius:10px;padding:10px;font-weight:700;cursor:pointer;font-size:14px}\
.card .err{color:#dc2626;font-size:13px;min-height:0}\
.ok{font-size:13.5px;color:#15803d;background:rgba(34,197,94,.1);border-radius:12px;padding:10px 12px}\
.foot{border-top:1px solid var(--line);padding:10px 12px 8px}\
.inp{display:flex;align-items:flex-end;gap:8px;border:1px solid var(--line);border-radius:16px;padding:6px 6px 6px 14px;background:var(--bg)}\
.inp:focus-within{border-color:var(--b);box-shadow:0 0 0 3px rgba(var(--brgb),.15)}\
textarea.t{flex:1;border:0;outline:0;resize:none;font-size:15px;max-height:120px;min-height:24px;padding:6px 0;background:transparent;color:var(--fg);line-height:1.45}\
.send{width:38px;height:38px;border-radius:12px;border:0;background:var(--b);color:#fff;cursor:pointer;display:grid;place-items:center;flex:none;transition:opacity .15s}\
.send:disabled{opacity:.4;cursor:default}.send svg{width:18px;height:18px}\
.prods{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;padding:2px 2px 8px;margin-top:8px;scrollbar-width:thin}\
.pc{flex:0 0 196px;scroll-snap-align:start;border:1px solid var(--line);border-radius:16px;background:var(--bg);overflow:hidden;display:flex;flex-direction:column;animation:pop .3s ease both}\
.prods.one .pc{flex-basis:min(280px,100%)}\
.pc .im{display:block;aspect-ratio:1/1;background:var(--bot);position:relative;overflow:hidden}\
.pc .im img{width:100%;height:100%;object-fit:cover;display:block;transition:transform .3s ease}\
.pc .im:hover img{transform:scale(1.04)}\
.pc .tag{position:absolute;top:8px;left:8px;font-size:11.5px;font-weight:700;padding:3px 8px;border-radius:999px;background:#dc2626;color:#fff}\
.pc .tag.out{background:#475467}\
.pc .bd{padding:10px 12px 12px;display:flex;flex-direction:column;gap:6px;flex:1}\
.pc .br{font-size:11.5px;color:var(--mut);text-transform:uppercase;letter-spacing:.04em}\
.pc .nm{font-weight:650;font-size:14px;line-height:1.3;color:var(--fg);text-decoration:none;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}\
.pc .nm:hover{color:var(--b)}\
.pc .pr{font-weight:750;font-size:15px}.pc .pr s{font-weight:500;color:var(--mut);font-size:13px;margin-left:6px}\
.pc select{width:100%;border:1px solid var(--line);border-radius:10px;padding:7px 8px;font-size:13.5px;background:var(--bg);color:var(--fg)}\
.pc .add{margin-top:auto;border:0;border-radius:10px;padding:9px 10px;font-weight:700;font-size:13.5px;cursor:pointer;background:var(--b);color:#fff;text-align:center;text-decoration:none;display:block}\
.pc .add:disabled{opacity:.55;cursor:default}.pc .add.done,.pc .add.done:disabled{background:#15803d;opacity:1}\
.pc .add.ghost{background:transparent;color:var(--b);border:1px solid rgba(var(--brgb),.4)}\
.pc .msg{font-size:12px;color:#b42318}\
.cartbar{display:flex;align-items:center;gap:10px;justify-content:space-between;border:1px solid rgba(34,197,94,.35);background:rgba(34,197,94,.08);border-radius:14px;padding:10px 12px;font-size:13.5px;animation:pop .25s ease both}\
.cartbar a{background:var(--b);color:#fff;text-decoration:none;font-weight:700;border-radius:10px;padding:8px 12px;white-space:nowrap}\
.pw{text-align:center;font-size:11.5px;color:var(--mut);margin-top:7px}.pw a{color:inherit}\
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}\
@keyframes pop{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}\
@keyframes blink{0%,80%,100%{opacity:.25;transform:translateY(0)}40%{opacity:.9;transform:translateY(-3px)}}\
@media (max-width:520px){.wa.open{bottom:0;right:0;left:0;top:0}.open .panel{position:fixed;inset:0;width:100%;max-width:none;height:100%;border-radius:0;bottom:0}.open .launch,.open .teaser{display:none}textarea.t,.card input,.card textarea,.pc select{font-size:16px}}\
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}\
";

  var I = {
    chat: '<svg class="chat" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/></svg>',
    x: '<svg class="x" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>',
    send: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
    min: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>',
    reset: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/></svg>',
  };

  // ---------------------------------------------------------- DOM
  var host, root, wrap, panel, log, input, sendBtn, badge, teaserEl, live;

  function build() {
    host = document.createElement("div");
    host.id = "wa-chat-root";
    root = host.attachShadow ? host.attachShadow({ mode: "open" }) : host;
    var style = document.createElement("style");
    style.textContent = CSS;
    root.appendChild(style);

    var pos = script.getAttribute("data-position") || cfg.position || "right";
    wrap = el("div", "wa " + (pos === "left" ? "left" : "right"));
    wrap.style.setProperty("--brand", cfg.color || "#2457ff");
    wrap.style.setProperty("--brand-rgb", hexRgb(cfg.color));

    panel = el("div", "panel");
    panel.setAttribute("role", "dialog");
    panel.setAttribute("aria-label", "Chat with " + cfg.businessName);

    var initial = esc((cfg.botName || cfg.businessName || "?").charAt(0).toUpperCase());
    var head = el("div", "head",
      '<div class="av">' + (cfg.avatar ? '<img src="' + esc(safeHref(cfg.avatar)) + '" alt="">' : initial) + "</div>" +
      '<div class="ht"><b>' + esc(cfg.botName) + "</b><span>" + esc(cfg.businessName) + " · replies instantly</span></div>" +
      '<button class="hb" data-a="reset" aria-label="Start a new conversation" title="New conversation">' + I.reset + "</button>" +
      '<button class="hb" data-a="close" aria-label="Minimize chat">' + I.min + "</button>");
    panel.appendChild(head);

    var acts = [];
    if (cfg.contact.phone) acts.push('<a class="act" href="tel:' + esc(cfg.contact.phone.replace(/[^\d+]/g, "")) + '">📞 Call</a>');
    if (cfg.contact.bookingUrl) acts.push('<a class="act" href="' + esc(safeHref(cfg.contact.bookingUrl)) + '" target="_blank" rel="noopener">📅 Book online</a>');
    if (cfg.leadCapture) acts.push('<button class="act" data-a="lead">✉️ Request a callback</button>');
    if (acts.length) panel.appendChild(el("div", "actions", acts.join("")));

    log = el("div", "log");
    log.setAttribute("role", "log");
    log.setAttribute("aria-live", "polite");
    panel.appendChild(log);

    var foot = el("div", "foot",
      '<form class="inp"><label class="sr" for="wa-t">Message</label><textarea id="wa-t" class="t" rows="1" placeholder="Ask a question…" maxlength="2000"></textarea>' +
      '<button class="send" type="submit" aria-label="Send" disabled>' + I.send + "</button></form>" +
      (cfg.branding ? '<div class="pw">AI assistant · Powered by ' + esc(cfg.agency) + "</div>" : ""));
    panel.appendChild(foot);
    input = foot.querySelector("textarea");
    sendBtn = foot.querySelector(".send");

    var launch = el("button", "launch", I.chat + I.x + '<span class="badge"></span>');
    launch.setAttribute("aria-label", "Open chat with " + cfg.businessName);
    launch.setAttribute("aria-expanded", "false");
    badge = launch.querySelector(".badge");

    live = el("div", "sr");
    live.setAttribute("aria-live", "assertive");

    wrap.appendChild(panel);
    wrap.appendChild(launch);
    wrap.appendChild(live);
    root.appendChild(wrap);
    document.body.appendChild(host);

    // Events
    launch.addEventListener("click", toggle);
    head.addEventListener("click", function (e) {
      var a = e.target.closest("[data-a]");
      if (!a) return;
      if (a.dataset.a === "close") close();
      if (a.dataset.a === "reset") reset();
    });
    panel.addEventListener("click", function (e) {
      var a = e.target.closest("[data-a='lead']");
      if (a) showLeadForm();
    });
    foot.querySelector("form").addEventListener("submit", function (e) {
      e.preventDefault();
      send(input.value);
    });
    input.addEventListener("input", function () {
      sendBtn.disabled = !input.value.trim() || busy;
      input.style.height = "auto";
      input.style.height = Math.min(input.scrollHeight, 120) + "px";
    });
    input.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && !e.shiftKey && !e.isComposing) {
        e.preventDefault();
        send(input.value);
      }
    });
    wrap.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && state.open) close();
    });

    render();
    // Re-open a chat the visitor left open, but not on phones, where it would cover the whole page.
    if ((state.open && window.innerWidth > 520) || script.getAttribute("data-open") === "true") open(true);
    else scheduleTeaser();
  }

  // ---------------------------------------------------------- render
  function render() {
    log.innerHTML = "";
    addBotBubble({ text: cfg.greeting });
    // Only the latest "added to cart" bar is shown, where it happened in the conversation.
    var lastCart = null;
    for (var j = 0; j < state.messages.length; j++) if (state.messages[j].role === "cart") lastCart = state.messages[j];
    for (var i = 0; i < state.messages.length; i++) {
      var m = state.messages[i];
      if (m === lastCart) log.appendChild(cartBarEl(m.text));
      if (m.role === "user") addUserBubble(m.text);
      else if (m.role === "assistant") addBotBubble(m);
      else if (m.role === "note") log.appendChild(el("div", "ok", esc(m.text)));
    }

    if (!state.messages.length) addChips();
    scroll();
  }

  function addUserBubble(text) {
    var row = el("div", "row me");
    row.appendChild(el("div", "bub", esc(text).replace(/\n/g, "<br>")));
    log.appendChild(row);
  }

  function addBotBubble(m) {
    var row = el("div", "row bot");
    var col = el("div", "", null);
    col.style.maxWidth = "100%";
    var bub = el("div", "bub", md(m.text || ""));
    if (!m.text) bub.style.display = "none";
    col.appendChild(bub);
    var prods = null;
    if (m.products && m.products.length) col.appendChild((prods = productsView(m.products)));
    if (m.id || (m.sources && m.sources.length)) col.appendChild(metaRow(m));
    row.appendChild(col);
    log.appendChild(row);
    return { bub: bub, col: col, prods: prods };
  }

  function metaRow(m) {
    var meta = el("div", "meta");
    (m.sources || []).forEach(function (s) {
      var a = el("a", "src", "↗ " + esc(s.title || s.url));
      a.href = safeHref(s.url);
      a.target = "_blank";
      a.rel = "noopener";
      meta.appendChild(a);
    });
    if (m.id) {
      ["up", "down"].forEach(function (r) {
        var b = el("button", "fb" + (m.rating === r ? " on" : ""), r === "up" ? "👍" : "👎");
        b.setAttribute("aria-label", r === "up" ? "Helpful" : "Not helpful");
        b.addEventListener("click", function () {
          m.rating = r;
          save();
          meta.querySelectorAll(".fb").forEach(function (x) { x.classList.remove("on"); });
          b.classList.add("on");
          post("/api/feedback", { botId: BOT, sessionId: state.sessionId, messageId: m.id, rating: r });
        });
        meta.appendChild(b);
      });
    }
    return meta;
  }

  function addChips() {
    if (!cfg.quickReplies || !cfg.quickReplies.length) return;
    var chips = el("div", "chips");
    cfg.quickReplies.forEach(function (q) {
      var c = el("button", "chip", esc(q));
      c.addEventListener("click", function () { chips.remove(); send(q); });
      chips.appendChild(c);
    });
    log.appendChild(chips);
  }

  function scroll() {
    requestAnimationFrame(function () { log.scrollTop = log.scrollHeight; });
  }

  // ---------------------------------------------------------- open/close
  var savedOverflow = null;
  function lockPage(lock) {
    // On phones the chat is full screen: stop the page behind it from scrolling.
    var d = document.documentElement;
    if (lock && window.innerWidth <= 520 && savedOverflow === null) { savedOverflow = d.style.overflow; d.style.overflow = "hidden"; }
    if (!lock && savedOverflow !== null) { d.style.overflow = savedOverflow; savedOverflow = null; }
  }
  function open(silent) {
    state.open = true;
    lockPage(true);
    save();
    hideTeaser();
    wrap.classList.add("open");
    wrap.querySelector(".launch").setAttribute("aria-expanded", "true");
    unread = 0;
    updateBadge();
    scroll();
    if (!silent || window.innerWidth > 520) setTimeout(function () { input && input.focus({ preventScroll: true }); }, 220);
  }
  function close() {
    state.open = false;
    lockPage(false);
    save();
    wrap.classList.remove("open");
    wrap.querySelector(".launch").setAttribute("aria-expanded", "false");
    wrap.querySelector(".launch").focus();
  }
  function toggle() { state.open ? close() : open(); }
  function updateBadge() {
    badge.textContent = unread;
    badge.style.display = unread ? "flex" : "none";
  }
  function reset() {
    // Stop any reply still streaming: it belongs to the old conversation.
    if (inflight) { try { inflight.abort(); } catch (e) {} inflight = null; }
    busy = false;
    state = { sessionId: uid(), messages: [], open: true, teaserSeen: true, leadDone: false };
    save();
    render();
    input.focus();
  }

  // Proactive greeting bubble, once per visitor session.
  function scheduleTeaser() {
    if (!cfg.teaser || state.teaserSeen || state.messages.length) return;
    setTimeout(function () {
      if (state.open || state.teaserSeen) return;
      state.teaserSeen = true;
      save();
      teaserEl = el("div", "teaser", "<b>" + esc(cfg.botName) + "</b>" + esc(cfg.greeting) + '<button class="tx" aria-label="Dismiss">×</button>');
      teaserEl.setAttribute("role", "status");
      teaserEl.addEventListener("click", function (e) {
        if (e.target.closest(".tx")) { e.stopPropagation(); hideTeaser(); return; }
        open();
      });
      wrap.appendChild(teaserEl);
      unread = 1;
      updateBadge();
    }, 6000);
  }
  function hideTeaser() { if (teaserEl) { teaserEl.remove(); teaserEl = null; } }

  // ---------------------------------------------------------- send + stream
  function post(path, body) {
    return fetch(API + path, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body) });
  }

  function send(text) {
    text = String(text || "").trim();
    if (!text || busy) return;
    if (!state.open) open();
    var chips = log.querySelector(".chips");
    if (chips) chips.remove();
    input.value = "";
    input.style.height = "auto";
    sendBtn.disabled = true;
    busy = true;

    state.messages.push({ role: "user", text: text });
    save();
    addUserBubble(text);

    var typingRow = el("div", "row bot", '<div class="bub typing" aria-label="Typing"><i></i><i></i><i></i></div>');
    log.appendChild(typingRow);
    scroll();

    var msg = { role: "assistant", text: "", sources: [], id: null, products: [] };
    var convo = state; // the conversation this reply belongs to
    var ctrl = typeof AbortController === "function" ? new AbortController() : null;
    inflight = ctrl;
    var started = false; // the server began a reply
    var finished = false; // set when the server's "done" event arrives
    var view = null;
    var pending = "";
    var raf = null;
    function flush() {
      raf = null;
      if (!view) { typingRow.remove(); view = addBotBubble({ text: "" }); }
      view.bub.innerHTML = md(msg.text);
      view.bub.style.display = msg.text ? "" : "none";
      scroll();
    }

    readCart()
      .then(function (cart) {
        return fetch(API + "/api/chat", {
          method: "POST",
          headers: { "content-type": "application/json" },
          body: JSON.stringify({ botId: BOT, sessionId: convo.sessionId, message: text, page: { url: location.href, title: document.title }, cart: cart || undefined }),
          signal: ctrl ? ctrl.signal : undefined,
        });
      })
      .then(function (res) {
        if (!res.ok || !res.body) {
          return res.json().catch(function () { return {}; }).then(function (j) {
            throw new Error(j.error || "Couldn't reach the assistant.");
          });
        }
        var reader = res.body.getReader();
        var dec = new TextDecoder();
        function pump() {
          return reader.read().then(function (r) {
            if (r.done) return;
            pending += dec.decode(r.value, { stream: true });
            var parts = pending.split("\n\n");
            pending = parts.pop();
            parts.forEach(function (part) {
              var line = part.split("\n").filter(function (l) { return l.indexOf("data: ") === 0; })[0];
              if (!line) return;
              var ev;
              try { ev = JSON.parse(line.slice(6)); } catch (e) { return; }
              if (ev.type === "start") { msg.id = ev.id; started = true; }
              else if (ev.type === "text") { msg.text += ev.text; if (!raf) raf = requestAnimationFrame(flush); }
              else if (ev.type === "sources") msg.sources = ev.sources;
              else if (ev.type === "products" && ev.products && ev.products.length) {
                msg.products = msg.products.concat(ev.products);
                if (raf) { cancelAnimationFrame(raf); raf = null; }
                flush();
                var box = productsView(msg.products);
                if (view.prods) view.prods.replaceWith(box);
                else view.col.appendChild(box);
                view.prods = box;
                scroll();
              }
              else if (ev.type === "error") { msg.text = msg.text || ev.message; if (!raf) raf = requestAnimationFrame(flush); }
              else if (ev.type === "lead") { convo.leadDone = true; }
              else if (ev.type === "done") { finished = true; }
            });
            return pump();
          });
        }
        return pump();
      })
      .catch(function (err) {
        if (convo !== state) return; // reset while streaming: nothing to report
        msg.text = msg.text || (err && err.message) || "Sorry, something went wrong.";
        msg.id = null;
      })
      .then(function () {
        if (inflight === ctrl) inflight = null;
        // The visitor started a new chat while this reply was streaming: drop it.
        if (convo !== state) {
          if (raf) cancelAnimationFrame(raf);
          typingRow.remove();
          return;
        }
        // Stream ended without the server's "done": the connection dropped mid-reply.
        if (started && !finished) {
          msg.incomplete = true;
          msg.id = null; // can't rate a reply the server never finished
          msg.text = (msg.text ? msg.text + "\n\n" : "") + "_The connection dropped before this reply finished. Please send your message again._";
        }
        if (raf) cancelAnimationFrame(raf);
        flush();
        view.col.appendChild(metaRow(msg));
        if (!msg.products.length) delete msg.products;
        if (msg.text || msg.products) { state.messages.push(msg); save(); }
        live.textContent = msg.text.slice(0, 300);
        busy = false;
        sendBtn.disabled = !input.value.trim();
        if (!state.open) { unread++; updateBadge(); }
        scroll();
      });
  }

  // ---------------------------------------------------------- lead form
  function showLeadForm() {
    if (!state.open) open();
    if (log.querySelector(".card")) { log.querySelector(".card input").focus(); return; }
    var card = el("form", "card",
      "<b>Leave your details and we'll get back to you</b>" +
      '<input name="name" placeholder="Your name" autocomplete="name" required maxlength="120">' +
      '<input name="phone" placeholder="Phone" type="tel" autocomplete="tel" maxlength="40">' +
      '<input name="email" placeholder="Email" type="email" autocomplete="email" maxlength="200">' +
      '<textarea name="need" rows="2" placeholder="How can we help?" maxlength="1000"></textarea>' +
      '<div class="err" role="alert"></div><button class="go" type="submit">Send</button>');
    card.addEventListener("submit", function (e) {
      e.preventDefault();
      var f = new FormData(card);
      var data = { botId: BOT, sessionId: state.sessionId, name: f.get("name"), phone: f.get("phone"), email: f.get("email"), need: f.get("need") };
      var errEl = card.querySelector(".err");
      if (!data.name || (!data.phone && !data.email)) { errEl.textContent = "Please add your name and a phone number or email."; return; }
      card.querySelector(".go").disabled = true;
      post("/api/lead", data)
        .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error); }); })
        .then(function () {
          var note = "Thanks, " + data.name + "! The " + cfg.businessName + " team will be in touch soon.";
          card.replaceWith(el("div", "ok", esc(note)));
          state.messages.push({ role: "note", text: note });
          state.leadDone = true;
          save();
        })
        .catch(function (err) { errEl.textContent = err.message || "Couldn't send. Please try again."; card.querySelector(".go").disabled = false; });
    });
    log.appendChild(card);
    card.querySelector("input").focus({ preventScroll: true });
    requestAnimationFrame(function () { log.scrollTop = log.scrollHeight; });
  }

  // ---------------------------------------------------------- boot
  window.WebAssociatesChat = {
    __loaded: true,
    open: function () { if (wrap) open(); else window.__waOpen = true; },
    close: function () { if (wrap) close(); },
    toggle: function () { if (wrap) toggle(); },
    send: function (t) { if (wrap) send(t); },
  };

  function boot() {
    fetch(API + "/api/bots/" + encodeURIComponent(BOT) + "/config")
      .then(function (r) { if (!r.ok) throw new Error("config " + r.status); return r.json(); })
      .then(function (c) {
        cfg = c;
        build();
        if (window.__waOpen) open();
      })
      .catch(function (e) { if (window.console) console.warn("[Web Associates chat] not loaded:", e.message); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", boot);
  else boot();
})();
