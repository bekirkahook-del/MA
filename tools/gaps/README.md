# Gap Finder

Finds holes in mnaprep.com compared to competitors. Read-only research tool: public pages only, robots.txt obeyed, one request per host every 1.5 s, cached 14 days. Keeps facts (titles, headings, word counts, schema, features). **Never copy their text into our site.**

## Run
```
node tools/gaps/run.mjs                  # crawl (cached) + analyze, ~6-8 min first time
node tools/gaps/run.mjs --offline        # re-analyze saved crawls, no network
node tools/gaps/run.mjs --only wsp,cfi --max 120
node tools/bots/gapfinder.mjs            # bot view of the last report (top 15 actions)
node --test tests/gaps.test.mjs
```
Output: `tools/bots/state/gaps/GAPS.md` (read this) and `report.json`. Raw crawl cache: `tools/gaps/cache/` (gitignored).

## What it checks
| Check | How |
|---|---|
| Missing topics | Every competitor sitemap URL + fetched page is matched to our closest page (TF-IDF on title, H1, slug, H2s). No match = gap. Gaps cluster into topics, scored by how many rivals cover it, page count, page type, depth. |
| App-only / noindex-only | Topic taught inside the app (js) or only on a noindex page = Google can't see it. |
| Pages to deepen | Pages we cover where a rival runs 1.6x+ the words, plus their H2 sections our page never mentions. |
| Page features | % of pages with FAQ schema, breadcrumbs, video, downloads, TOC, author, updated date, tables, email capture, interactive inputs, 1,500+ words. |
| Page types | Counts of tools, templates, interview, salary, career, glossary, quiz pages per site vs us. |
| Freshness | Median days since sitemap lastmod, per site. |
| Offers | Prices, free hooks, formats from `tools/bots/state/learn/competitors.json`. |

Competitors and thresholds live in `config.json`. Scores rank work; they are not traffic numbers.
