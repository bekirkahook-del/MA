#!/usr/bin/env node
// Gap Finder: what competitors have that mnaprep.com does not.
// Usage:
//   node tools/gaps/run.mjs                 crawl (uses 14-day cache) + analyze + write report
//   node tools/gaps/run.mjs --offline       analyze saved crawls only, no network
//   node tools/gaps/run.mjs --only wsp,biws --max 120
// Output: tools/bots/state/gaps/report.json and tools/bots/state/gaps/GAPS.md
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { crawlSite } from "./crawl.mjs";
import { indexOurs } from "./ours.mjs";
import { analyze } from "./analyze.mjs";

const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, "..", "..");
const CACHE = path.join(HERE, "cache"), OUT = path.join(ROOT, "tools/bots/state/gaps");
const a = process.argv.slice(2), flag = n => a.includes("--" + n), opt = n => { const i = a.indexOf("--" + n); return i >= 0 ? a[i + 1] : null; };
const log = (...m) => console.error(...m);

export async function main() {
  const cfg = JSON.parse(fs.readFileSync(path.join(HERE, "config.json"), "utf8"));
  if (opt("max")) cfg.maxPages = +opt("max");
  const only = opt("only") ? opt("only").split(",") : null;
  const list = cfg.competitors.filter(c => !only || only.includes(c.id));
  fs.mkdirSync(CACHE, { recursive: true });

  const saved = id => { try { return JSON.parse(fs.readFileSync(path.join(CACHE, id + ".crawl.json"), "utf8")); } catch (e) { return null; } };
  let comps;
  if (flag("offline")) comps = cfg.competitors.map(c => saved(c.id)).filter(Boolean);
  else {
    // sites run in parallel; each site is still one request at a time
    comps = (await Promise.all(list.map(async s => {
      try { const r = await crawlSite(s, cfg, CACHE, log); fs.writeFileSync(path.join(CACHE, s.id + ".crawl.json"), JSON.stringify(r)); return r; }
      catch (e) { log(`${s.name}: failed (${e.message}), using last saved crawl if any`); return saved(s.id); }
    }))).filter(Boolean);
    if (only) for (const c of cfg.competitors) if (!only.includes(c.id)) { const s = saved(c.id); if (s) comps.push(s); }
  }
  if (!comps.length) { log("No competitor data. Run without --offline first."); process.exit(1); }

  log("Indexing our site...");
  const ours = indexOurs(ROOT, cfg);
  let facts = null; try { facts = JSON.parse(fs.readFileSync(path.join(ROOT, "tools/bots/state/learn/competitors.json"), "utf8")); } catch (e) {}
  const rep = analyze({ ours, comps, facts, cfg });
  rep.crawl = comps.map(c => ({ id: c.site.id, crawled: c.crawled, fetched: c.pages.length, stats: c.stats }));
  fs.mkdirSync(OUT, { recursive: true });
  fs.writeFileSync(path.join(OUT, "report.json"), JSON.stringify(rep, null, 1));
  fs.writeFileSync(path.join(OUT, "GAPS.md"), markdown(rep));
  log(`Done. ${rep.actions.length} actions, ${rep.topics.length} topic gaps, ${rep.deepen.length} pages to deepen.`);
  log(`Report: tools/bots/state/gaps/GAPS.md`);
  return rep;
}

const tbl = (head, rows) => [`| ${head.join(" | ")} |`, `|${head.map(() => "---").join("|")}|`, ...rows.map(r => `| ${r.map(x => String(x ?? "-").replace(/\|/g, "/")).join(" | ")} |`)].join("\n");
export function markdown(r) {
  const S = r.sites, o = [];
  o.push(`# Competitor gap report`, ``, `Generated ${r.generated.slice(0, 10)}. Facts from public pages only (titles, headings, counts). Do not copy their text.`, ``);
  o.push(`## Top actions`, ``, tbl(["#", "Kind", "Score", "What"], r.actions.slice(0, 30).map((x, i) => [i + 1, x.kind, x.score, x.what])), ``);
  o.push(`## Scoreboard`, ``, tbl(["Site", "Sitemap URLs", "On-topic", "Fetched", "Median words", "Median age (days)", "% we cover"],
    [["**mnaprep (us)**", r.us.sitemapUrls, r.us.indexable + " indexable", r.us.pages, r.us.medianWords, r.us.medianAgeDays, "-"], ...S.map(s => [s.name, s.sitemapUrls, s.onScope, s.fetched, s.medianWords, s.medianAgeDays, s.coveredByUs + "%"])]), ``);
  const F = Object.keys(r.us.features);
  o.push(`## Page features (% of pages)`, ``, tbl(["Feature", "us", ...S.map(s => s.id)], F.map(k => [k, r.us.features[k], ...S.map(s => s.fetched >= 10 ? s.features[k] : "-")])), ``);
  const T = [...new Set([...Object.keys(r.us.types), ...S.flatMap(s => Object.keys(s.types))])].sort();
  o.push(`## Page types (count)`, ``, tbl(["Type", "us", ...S.map(s => s.id)], T.map(t => [t, r.us.types[t] || 0, ...S.map(s => s.types[t] || 0)])), ``);
  o.push(`## Missing topics`, ``, `Status: missing = no page of ours matches. app-only = taught in the app, no public page. noindex-only = only on a noindex page. thin-match = weak match.`, ``,
    tbl(["Score", "Topic", "Type", "Status", "Sites", "Pages", "Avg words", "Example"], r.topics.slice(0, 60).map(t => [t.score, t.label.slice(0, 70), t.type, t.status, t.sites.join(" "), t.pages, t.avgWords, t.examples[0]?.url])), ``);
  o.push(`## Pages to deepen`, ``, ...r.deepen.slice(0, 25).flatMap(d => [`- **${d.ours}** — ${d.ourWords} words, ${d.ourH2} sections. Rivals: ${d.rivals.map(x => `${x.site} ${x.words}w`).join(", ")}.`, ...(d.missingSections.length ? [`  - Sections you lack: ${d.missingSections.slice(0, 6).map(m => `${m.heading} (${m.sites.join("/")})`).join("; ")}`] : [])]), ``);
  if (r.offer.length) o.push(`## Offers (from state/learn/competitors.json)`, ``, tbl(["Site", "Prices", "Free hooks", "Formats"], r.offer.map(s => [s.name, (s.prices || []).join("; "), (s.free || []).join("; "), (s.formats || []).join("; ")])), ``);
  o.push(`## Coverage of competitor URLs`, ``, Object.entries(r.coverage).map(([k, v]) => `- ${k}: ${v}`).join("\n"), ``);
  return o.join("\n");
}

if (process.argv[1] && fileURLToPath(import.meta.url) === path.resolve(process.argv[1])) main().catch(e => { console.error(e.stack || e.message); process.exit(1); });
