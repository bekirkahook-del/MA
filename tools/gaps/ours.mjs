// Gap Finder: index our own site from the repo files (no network). Same facts as the competitor crawl.
import fs from "node:fs";
import path from "node:path";
import { extract, parseSitemap, bodyText, words } from "./lib.mjs";

export function indexOurs(root, cfg) {
  const base = cfg.ours.base.replace(/\/$/, ""), skip = new Set(cfg.ours.skipDirs);
  const sm = (() => { try { return parseSitemap(fs.readFileSync(path.join(root, "sitemap.xml"), "utf8")).urls; } catch (e) { return []; } })();
  const lastmod = new Map(sm.map(u => [u.loc.replace(/\/$/, ""), u.lastmod]));
  const pages = [];
  const walk = d => {
    for (const e of fs.readdirSync(path.join(root, d), { withFileTypes: true })) {
      if (e.name.startsWith(".") || skip.has(e.name)) continue;
      const rel = path.join(d, e.name);
      if (e.isDirectory()) { walk(rel); continue; }
      if (!/\.html?$/.test(e.name) || /^(404|google|d[0-9a-f]{20,})/.test(e.name)) continue;
      const url = base + "/" + rel.replace(/\\/g, "/").replace(/(^|\/)index\.html?$/, "$1").replace(/\.html?$/, "");
      const html = fs.readFileSync(path.join(root, rel), "utf8");
      const p = extract(html, url.endsWith("/") || /\.\w+$/.test(url) ? url : url + "/");
      p.file = rel; p.terms = new Set(words(bodyText(html))); p.lastmod = lastmod.get(p.url.replace(/\/$/, "")) || ""; p.inSitemap = lastmod.has(p.url.replace(/\/$/, ""));
      pages.push(p);
    }
  };
  walk("");
  // The app (lessons, drills, mock interviews) lives in JS. It counts as "covered in app" but is not indexable by Google.
  // Split into ~900-char chunks so a topic must be taught in one place, not scattered words.
  const raw = cfg.ours.appFiles.map(f => { try { return fs.readFileSync(path.join(root, f), "utf8"); } catch (e) { return ""; } }).join("\n");
  const strs = (raw.match(/(["'`])(?:(?!\1)[^\\\n]|\\.){40,}\1/g) || []).map(s => s.slice(1, -1).replace(/<[^>]+>/g, " "));
  const app = []; let buf = "";
  for (const s of strs) { buf += " " + s; if (buf.length > 900) { app.push(buf); buf = ""; } }
  if (buf) app.push(buf);
  return { pages, sitemapCount: sm.length, app };
}
