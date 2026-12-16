// Knowledge base: splits crawled pages into chunks and ranks them with BM25,
// so each chat answer is grounded in the client's own website.

const STOP = new Set(
  "a an and are as at be but by can do does for from has have how i if in is it its me my of on or our so than that the their them then there these they this to us was we what when where which who why will with you your yours".split(" "),
);

export function tokenize(s) {
  return String(s)
    .toLowerCase()
    .normalize("NFKD")
    .replace(/[̀-ͯ]/g, "")
    .split(/[^a-z0-9$]+/)
    .filter((w) => w.length > 1 && !STOP.has(w))
    .map((w) => (w.length > 4 && w.endsWith("s") && !w.endsWith("ss") ? w.slice(0, -1) : w));
}

export function buildChunks(pages, { size = 900, overlap = 150 } = {}) {
  const chunks = [];
  for (const p of pages) {
    const text = p.text;
    // Prefer breaking at section headings and paragraphs.
    const parts = text.split(/\n(?=## )/);
    let buf = "";
    const flush = () => {
      const t = buf.trim();
      if (t.length > 30) chunks.push({ url: p.url, title: p.title, text: t });
      buf = "";
    };
    for (const part of parts) {
      if ((buf + "\n" + part).length <= size) {
        buf += (buf ? "\n" : "") + part;
        continue;
      }
      flush();
      if (part.length <= size) {
        buf = part;
        continue;
      }
      for (let i = 0; i < part.length; i += size - overlap) {
        buf = part.slice(i, i + size);
        flush();
      }
    }
    flush();
  }
  return chunks;
}

// Tokenizing every chunk is the expensive part, so it's done once per knowledge base, not per message.
const chunkIndex = new WeakMap();
function indexChunks(chunks) {
  let idx = chunkIndex.get(chunks);
  if (idx) return idx;
  const docs = chunks.map((c) => tokenize(`${c.title} ${c.text}`));
  const avg = docs.reduce((s, d) => s + d.length, 0) / docs.length || 1;
  const df = new Map();
  for (const d of docs) for (const t of new Set(d)) df.set(t, (df.get(t) || 0) + 1);
  idx = { docs, avg, df };
  chunkIndex.set(chunks, idx);
  return idx;
}

export function search(chunks, query, k = 6) {
  if (!chunks?.length) return [];
  const q = [...new Set(tokenize(query))];
  if (!q.length) return chunks.slice(0, Math.min(k, 3));
  const { docs, avg, df } = indexChunks(chunks);
  const N = docs.length;
  const k1 = 1.4;
  const b = 0.75;
  const scored = docs.map((d, i) => {
    const tf = new Map();
    for (const t of d) tf.set(t, (tf.get(t) || 0) + 1);
    let score = 0;
    for (const t of q) {
      const f = tf.get(t);
      if (!f) continue;
      const idf = Math.log(1 + (N - df.get(t) + 0.5) / (df.get(t) + 0.5));
      score += idf * ((f * (k1 + 1)) / (f + k1 * (1 - b + (b * d.length) / avg)));
    }
    return { i, score };
  });
  scored.sort((a, b) => b.score - a.score);
  const top = scored.filter((s) => s.score > 0).slice(0, k).map((s) => chunks[s.i]);
  // Nothing matched: give the model the homepage overview so it can still help.
  return top.length ? top : chunks.slice(0, 2);
}
