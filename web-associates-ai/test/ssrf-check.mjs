// Dev check: with ALLOW_LOCAL_CRAWL off, the crawler refuses private and loopback addresses,
// including hostnames that resolve to them ("localtest.me" resolves to 127.0.0.1).
import { fetchText, normalizeUrl } from "../src/crawler.js";
delete process.env.ALLOW_LOCAL_CRAWL;
let bad = 0;
for (const u of ["http://127.0.0.1:8787/", "http://[::1]:8787/", "http://2130706433:8787/", "http://169.254.169.254/latest/meta-data/", "http://localtest.me:8787/", "http://10.0.0.1/"]) {
  const r = await fetchText(u, 4000);
  const ok = !r.ok && (r.error === "blocked-host" || r.status === 0);
  if (!ok) bad++;
  console.log(`${ok ? "BLOCKED" : "!! FETCHED"}  ${u}  (${r.error || r.status})`);
}
console.log("normalizeUrl('localhost') =", normalizeUrl("localhost"));
console.log(bad ? `${bad} NOT BLOCKED` : "All private addresses blocked");
