#!/usr/bin/env python3
"""SEO / AI-search hygiene for guides. Safe to rerun.

1. Article schema: adds author (M&A Prep org), publisher logo and image
   (from og:image) where missing. Clear authorship and a logo help Google
   and AI answer engines trust and cite the page.
2. Freshness: pages that carry a calculator or template download get
   dateModified + the visible "Updated" date set to --date (default: today),
   but only when given --bump. Use it after real content changes.
3. sitemap.xml: every guide's <lastmod> = its Article dateModified, so the
   IndexNow ping (netlify/functions/deploy-succeeded.mjs, last 3 days of
   lastmod) tells Bing and AI search about the change.
Usage: python3 tools/seo_boost.py [--bump] [--date YYYY-MM-DD]
"""
import datetime, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
ORG = {"@type": "Organization", "name": "M&A Prep", "alternateName": "mnaprep", "url": "https://mnaprep.com/"}
PUB = {"@type": "Organization", "name": "M&A Prep", "alternateName": "mnaprep", "url": "https://mnaprep.com",
       "logo": {"@type": "ImageObject", "url": "https://mnaprep.com/favicon-512.png", "width": 512, "height": 512}}
LD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def main():
    bump = "--bump" in sys.argv
    date = sys.argv[sys.argv.index("--date") + 1] if "--date" in sys.argv else datetime.date.today().isoformat()
    y, m, d = map(int, date.split("-"))
    nice = f"{MON[m - 1]} {d}, {y}"
    mods, n_schema, n_bump = {}, 0, 0
    for p in sorted(ROOT.glob("guides/*/index.html")):
        s = p.read_text(encoding="utf-8")
        if re.search(r'name="robots"[^>]*noindex', s):
            continue
        og = re.search(r'property="og:image" content="([^"]+)"', s)
        fresh = bump and ('class="calcbox"' in s)

        def fix(mt):
            nonlocal n_schema
            try:
                j = json.loads(mt.group(2))
            except ValueError:
                return mt.group(0)
            if not isinstance(j, dict) or j.get("@type") != "Article":
                return mt.group(0)
            before = json.dumps(j, sort_keys=True)
            j.setdefault("author", ORG)
            pub = j.get("publisher") or {}
            if "logo" not in pub:
                j["publisher"] = PUB
            for k in ("author", "publisher"):  # Google "corrected" mnaprep to MiaPrep (Dec 28, 2026)
                if isinstance(j.get(k), dict) and j[k].get("name") == "M&A Prep":
                    j[k].setdefault("alternateName", "mnaprep")
            if og and "image" not in j:
                j["image"] = og.group(1)
            if fresh and j.get("dateModified", "") < date:
                j["dateModified"] = date
            mods[p.parent.name] = j.get("dateModified") or j.get("datePublished")
            if json.dumps(j, sort_keys=True) != before:
                n_schema += 1
                return mt.group(1) + json.dumps(j, ensure_ascii=False) + mt.group(3)
            return mt.group(0)

        s2 = LD.sub(fix, s)
        if fresh:
            s3 = re.sub(r'Updated <time datetime="(\d{4}-\d\d-\d\d)">[^<]*</time>',
                        lambda mt: mt.group(0) if mt.group(1) >= date else f'Updated <time datetime="{date}">{nice}</time>', s2, count=1)
            if s3 != s2:
                n_bump += 1
            s2 = s3
        if s2 != s:
            p.write_text(s2, encoding="utf-8")
    sm = ROOT / "sitemap.xml"
    x = sm.read_text(encoding="utf-8")
    n_sm = 0

    def lm(mt):
        nonlocal n_sm
        slug, cur = mt.group(2), mt.group(4)
        new = mods.get(slug)
        if new and new > cur:
            n_sm += 1
            return f"{mt.group(1)}{new}{mt.group(5)}"
        return mt.group(0)
    x = re.sub(r'(<url><loc>https://mnaprep\.com/guides/([^/<]+)/</loc><lastmod>)((\d{4}-\d\d-\d\d))(</lastmod>)', lm, x)
    sm.write_text(x, encoding="utf-8")
    print(f"schema updated on {n_schema} guides, {n_bump} visible dates bumped, {n_sm} sitemap lastmods moved forward")


if __name__ == "__main__":
    main()
