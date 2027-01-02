#!/usr/bin/env python3
"""Shop bridge: sends mnaprep.com readers to the Blue Chip Financial store (Dec 14, 2026).

Builds three things from the store's PUBLIC product list (no keys needed):
  1. /shop/index.html   - templates + merch cards, live prices as of the build
  2. /links/ "Shop" block (between <!--shop--> markers)
  3. a small product box on matching guides (between <!--shopbox--> markers, above "More free guides")

Every card text is the first sentence of the store's own listing, so the page never claims more than the
listing does. Prices come from the store at build time: rerun after any price change.
Clicks fire the funnel events shop_click + shop_<key> (owner stats page, via js/grow.js maEv).

The store decides open or closed: if it answers 402 (Shopify bill unpaid), every store link comes off the
site (closed notice on /shop/, empty /links/ block, empty guide boxes). Once the store loads again, the same
command puts everything back with live prices. Any other store error changes nothing.
After either one: python3 tools/llms_build.py, then stage.

  python3 tools/shop_build.py            # check the store, then show or hide everything
  python3 tools/shop_build.py --hide     # hide without checking
  python3 tools/shop_build.py --offline  # rebuild from tools/bots/state/shop/products.json (refused while hidden)
"""
import html, json, os, re, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = "https://bluechipfinancial.myshopify.com"
CACHE = os.path.join(ROOT, "tools/bots/state/shop/products.json")

# (handle, short event key). Order = order on the page.
GROUPS = [
    ("For recruiting", [
        ("stock-pitch-lite-free-excel-worksheet", "pitch_lite"),
        ("stock-pitch-template-excel", "pitch_pro"),
        ("finance-internship-kit-tracker-resume-guide", "intern_kit"),
        ("finance-student-starter-bundle-all-5-files", "bundle"),
    ]),
    ("For your own money", [
        ("budget-net-worth-tracker-excel", "budget"),
        ("beginner-investing-cheat-sheet-pdf", "investing"),
        ("paycheck-budget-savings-challenge", "paycheck"),
        ("debt-payoff-planner", "debt"),
    ]),
    ("Merch", [
        ("finance-bro-tee-1", "tee_bro"),
        ("future-analyst-tee-1", "tee_analyst"),
        ("lets-circle-back-tee-1", "tee_circle"),
        ("9-5er-tee-1", "tee_95"),
    ]),
]

# guide slug -> (handle, key, headline, button)
GUIDE_BOX = {
    "how-to-pitch-a-stock-interview": ("stock-pitch-lite-free-excel-worksheet", "pitch_lite", "Free Excel sheet for your pitch", "Get it free"),
    "hedge-fund-interview-questions-stock-pitch": ("stock-pitch-lite-free-excel-worksheet", "pitch_lite", "Free Excel sheet for your pitch", "Get it free"),
    "investment-banking-recruiting-timeline": ("finance-internship-kit-tracker-resume-guide", "intern_kit", "Track every firm in one sheet", "See what's inside"),
    "finance-internships-for-freshmen": ("finance-internship-kit-tracker-resume-guide", "intern_kit", "Track every firm in one sheet", "See what's inside"),
    "cold-email-investment-banking": ("finance-internship-kit-tracker-resume-guide", "intern_kit", "Track every email and follow-up", "See what's inside"),
    "coffee-chat-questions": ("finance-internship-kit-tracker-resume-guide", "intern_kit", "Track every coffee chat and follow-up", "See what's inside"),
    "finance-internships": ("finance-internship-kit-tracker-resume-guide", "intern_kit", "Track every firm in one sheet", "See what's inside"),
    "junior-year-finance-internships": ("finance-internship-kit-tracker-resume-guide", "intern_kit", "Track every firm in one sheet", "See what's inside"),
    "sophomore-finance-internships": ("finance-internship-kit-tracker-resume-guide", "intern_kit", "Track every firm in one sheet", "See what's inside"),
    "finance-internship-resume": ("finance-internship-kit-tracker-resume-guide", "intern_kit", "Resume guide and tracker in one kit", "See what's inside"),
}

E = html.escape


def hidden():
    f = os.path.join(ROOT, "shop/index.html")
    return os.path.exists(f) and "<!--shop-closed-->" in open(f, encoding="utf-8").read()


def load():
    """The store's product list, or None when the store is closed."""
    if "--hide" in sys.argv:
        return None
    if "--offline" in sys.argv:
        if hidden():
            sys.exit("shop: links are hidden because the store is closed; run without --offline to check it again")
        return json.load(open(CACHE))
    req = urllib.request.Request(STORE + "/products.json?limit=100", headers={"User-Agent": "mnaprep-shop-build"})
    try:
        data = json.load(urllib.request.urlopen(req, timeout=30))
    except urllib.error.HTTPError as e:
        if e.code == 402:
            return None
        raise
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(data, open(CACHE, "w"), indent=1)
    return data


def first_sentence(body):
    t = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body or ""))).strip()
    m = re.match(r"(.+?[.!?])(\s|$)", t)
    s = (m.group(1) if m else t)[:160]
    return s


def price(p):
    v = float(p["variants"][0]["price"])
    return "Free" if v == 0 else "$%.2f" % v if v % 1 else "$%d" % v


def url(handle, key, medium, content=""):
    u = "%s/products/%s?utm_source=mnaprep&utm_medium=%s&utm_campaign=%s" % (STORE, handle, medium, key)
    return u + ("&utm_content=" + content if content else "")


def img(p, w=400):
    if not p["images"]:
        return ""
    s = p["images"][0]["src"]
    return s + ("&" if "?" in s else "?") + "width=%d" % w


def onclick(key):
    return "window.maEv&&(maEv('shop_click'),maEv('shop_%s'))" % key


def build_shop(by):
    cards = []
    for title, items in GROUPS:
        cards.append('<h2>%s</h2><div class="g">' % E(title))
        for handle, key in items:
            p = by.get(handle)
            if not p:
                continue
            cards.append(
                '<a class="c" href="%s" data-u="%s" onclick="%s"><img src="%s" alt="%s" loading="lazy" width="400" height="400">'
                '<span class="t">%s</span><span class="d">%s</span><span class="p">%s</span></a>'
                % (E(url(handle, key, "shop")), E(url(handle, key, "shop")), onclick(key), E(img(p)), E(p["title"]),
                   E(p["title"]), E(first_sentence(p["body_html"])), price(p)))
        cards.append("</div>")
    return """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Shop: finance templates and merch | M&amp;A Prep</title>
<meta name="description" content="Excel templates and merch for finance students: free stock pitch sheet, internship tracker, starter bundle, tees.">
<meta name="robots" content="noindex, follow"><link rel="canonical" href="https://mnaprep.com/shop/">
<meta name="theme-color" content="#13203B"><link rel="icon" href="/favicon-512.png"><link rel="stylesheet" href="/fonts/fonts.css">
<style>:root{--paper:#EEF1F5;--sheet:#fff;--ink:#13203B;--ink-2:#4A5672;--rule:#D3D9E4;--cobalt:#2448D8}*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 'IBM Plex Sans',system-ui,sans-serif}
.w{max-width:960px;margin:0 auto;padding:32px 16px 60px}.crumb{font-size:14px;color:var(--ink-2)}.crumb a{color:var(--ink-2)}
h1{font:800 32px/1.1 Archivo,sans-serif;margin:10px 0 6px}.sub{color:var(--ink-2);margin:0 0 8px;max-width:640px}
h2{font:700 20px Archivo,sans-serif;margin:30px 0 12px}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:14px}
a.c{display:flex;flex-direction:column;background:var(--sheet);border:1px solid var(--rule);border-radius:14px;overflow:hidden;color:var(--ink);text-decoration:none;transition:transform .12s,border-color .12s}
a.c:hover{transform:translateY(-2px);border-color:var(--cobalt)}a.c img{width:100%;height:auto;aspect-ratio:1;object-fit:cover;background:var(--paper)}
.t{font-weight:700;padding:12px 12px 4px;line-height:1.3;font-size:15px}.d{font-size:13px;color:var(--ink-2);padding:0 12px;flex:1}.p{font-weight:700;color:var(--cobalt);padding:10px 14px 14px}
.f{margin-top:34px;color:var(--ink-2);font-size:13px;max-width:640px}</style></head><body><main class="w">
<p class="crumb"><a href="/">M&amp;A Prep</a> › Shop</p>
<h1>Templates and merch</h1>
<p class="sub">Excel tools for recruiting and your own money, plus a few tees. Sold on our store, Blue Chip Financial. Checkout runs on Shopify.</p>
{{CARDS}}
<p class="f">Prices as listed on the store when this page was built; the store shows the current price at checkout. Educational only, not financial advice.</p>
</main>
<script>/* pass the visitor's own source (ig, fb, tiktok) through to the store */
(function(){try{var s=(new URLSearchParams(location.search).get("utm_source")||"").replace(/[^a-z0-9_-]/gi,"").slice(0,30);if(!s)return;document.querySelectorAll("a.c").forEach(function(a){a.href=a.getAttribute("data-u")+"&utm_content="+s})}catch(e){}})();</script>
<script src="/js/hit.js" defer></script><script src="/js/grow.js" defer></script>
</body></html>
""".replace("{{CARDS}}", "\n".join(cards))


def build_closed():
    """/shop/ while the store is closed: same look, no store links, points to our own free templates."""
    page = build_shop({})
    page = re.sub(r'<p class="sub">.*?<p class="f">.*?</p>',
                  '<!--shop-closed--><p class="sub">Our store is closed right now.</p>\n'
                  '<p class="sub">Need a model today? Our <a href="/tools/excel-templates/">Excel templates</a> are free '
                  'on this site.</p>', page, flags=re.S)
    page = re.sub(r"<script>/\* pass the visitor.*?</script>\n", "", page, flags=re.S)
    return re.sub(r'(<meta name="description" content=")[^"]*', r"\1The M&amp;A Prep store is closed right now.", page)


def hide():
    open(os.path.join(ROOT, "shop/index.html"), "w", encoding="utf-8").write(build_closed())
    files = [os.path.join(ROOT, "links/index.html")]
    files += [os.path.join(ROOT, "guides", slug, "index.html") for slug in GUIDE_BOX]
    for f in files:
        s = open(f, encoding="utf-8").read()
        # markers stay, so the next open build knows where each block goes
        s = re.sub(r"<!--(shop|shopbox)-->.*?<!--/\1-->", r"<!--\1--><!--/\1-->", s, flags=re.S)
        open(f, "w", encoding="utf-8").write(s)


LINKS_BLOCK = """<!--shop--><div class="k">Shop</div>
<a class="b" href="%s" onclick="%s"><span class="i">📈</span><span>Free stock pitch sheet (Excel)<small>Type 3 numbers, get bear / base / bull targets</small></span></a>
<a class="b" href="/shop/?utm_source=links"><span class="i">🛍️</span><span>Templates and merch<small>Internship tracker, starter bundle, tees</small></span></a>
<!--/shop-->"""


def build_links():
    f = os.path.join(ROOT, "links/index.html")
    s = open(f, encoding="utf-8").read()
    block = LINKS_BLOCK % (E(url("stock-pitch-lite-free-excel-worksheet", "pitch_lite", "links")), onclick("pitch_lite"))
    if "<!--shop-->" in s:
        s = re.sub(r"<!--shop-->.*?<!--/shop-->", lambda m: block, s, flags=re.S)
    else:
        s = s.replace('<div class="k">Community</div>', block + '\n<div class="k">Community</div>', 1)
    # count /links visits + let the Shop buttons fire their click events
    if "/js/hit.js" not in s:
        s = s.replace("</body></html>", '<script src="/js/hit.js" defer></script><script src="/js/grow.js" defer></script>\n</body></html>', 1)
    # stale since Nov 17 launch day
    s = s.replace("<small>Launching Nov 17, support us</small>", "<small>M&amp;A Prep on Product Hunt</small>")
    open(f, "w", encoding="utf-8").write(s)


def build_guides(by):
    n = 0
    for slug, (handle, key, head, btn) in GUIDE_BOX.items():
        f = os.path.join(ROOT, "guides", slug, "index.html")
        p = by.get(handle)
        if not os.path.exists(f) or not p:
            continue
        s = open(f, encoding="utf-8").read()
        box = ('<!--shopbox--><div data-shop="1" style="display:flex;gap:16px;align-items:center;margin:30px 0;padding:16px;border:1px solid var(--rule,#D3D9E4);border-radius:14px;background:var(--sheet,#fff)">'
               '<img src="%s" alt="" width="96" height="96" loading="lazy" style="width:96px;height:96px;border-radius:10px;object-fit:cover;flex:none">'
               '<div style="flex:1;min-width:0"><div style="font-weight:700">%s</div>'
               '<div style="font-size:15px;color:var(--ink-2,#4A5672);margin:2px 0 8px">%s %s.</div>'
               '<a href="%s" onclick="%s" style="font-weight:700">%s &rarr;</a>'
               ' <span style="font-size:13px;color:var(--ink-2,#4A5672)">On our store, Blue Chip Financial.</span></div></div><!--/shopbox-->'
               % (E(img(p, 200)), E(head), E(first_sentence(p["body_html"])),
                  "Free" if price(p) == "Free" else price(p), E(url(handle, key, "guide", slug)),
                  onclick(key), E(btn)))
        if "<!--shopbox-->" in s:
            s = re.sub(r"<!--shopbox-->.*?<!--/shopbox-->", lambda m: box, s, flags=re.S)
        elif "<h2>More free guides</h2>" in s:
            s = s.replace("<h2>More free guides</h2>", box + "<h2>More free guides</h2>", 1)
        else:
            continue
        open(f, "w", encoding="utf-8").write(s)
        n += 1
    return n


def main():
    data = load()
    if data is None:
        hide()
        print("shop: store closed, all store links hidden")
        return
    by = {p["handle"]: p for p in data["products"]}
    missing = [h for _, items in GROUPS for h, _ in items if h not in by]
    os.makedirs(os.path.join(ROOT, "shop"), exist_ok=True)
    open(os.path.join(ROOT, "shop/index.html"), "w", encoding="utf-8").write(build_shop(by))
    build_links()
    n = build_guides(by)
    print("shop: %d products on store, %d guide boxes, missing: %s" % (len(by), n, missing or "none"))


if __name__ == "__main__":
    main()
