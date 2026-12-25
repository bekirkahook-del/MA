// Tiny data store. Every collection is held in memory and written back (debounced) after changes.
//   - With DATABASE_URL set (production): saved to Postgres (Supabase), one row per record in
//     web_associates.records. Only rows that changed since the last save are written.
//   - Without it (local development): saved to data/<name>.json files.
// Call `await initStore()` once before serving requests.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const DATABASE_URL = process.env.DATABASE_URL || "";
const COLLECTIONS = ["bots", "conversations", "leads", "prospects"];

const DATA_DIR = process.env.DATA_DIR
  ? path.resolve(process.env.DATA_DIR)
  : path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "data");

const collections = new Map();
const timers = new Map();
const saved = new Map(); // collection -> Map(id -> JSON last written), database mode only
const inflight = new Set(); // pending database writes, awaited on shutdown
let sql = null;

export const storeMode = () => (DATABASE_URL ? "database" : "files");

/** Load everything into memory. In database mode this connects and reads all records. */
export async function initStore() {
  if (!DATABASE_URL) {
    fs.mkdirSync(DATA_DIR, { recursive: true });
    return;
  }
  const { default: postgres } = await import("postgres");
  // Supabase's pooler; prepared statements stay off so the transaction pooler works too.
  sql = postgres(DATABASE_URL, { ssl: "require", max: 4, prepare: false, idle_timeout: 30, connect_timeout: 15 });
  const rows = await sql`select collection, id, data from web_associates.records`;
  for (const name of COLLECTIONS) {
    collections.set(name, []);
    saved.set(name, new Map());
  }
  for (const r of rows) {
    if (typeof r.data === "string") r.data = JSON.parse(r.data); // tolerate rows stored as text
    if (!collections.has(r.collection)) {
      collections.set(r.collection, []);
      saved.set(r.collection, new Map());
    }
    collections.get(r.collection).push(r.data);
    saved.get(r.collection).set(r.id, JSON.stringify(r.data));
  }
}

function load(name) {
  if (collections.has(name)) return collections.get(name);
  let rows = [];
  if (!sql) {
    try {
      rows = JSON.parse(fs.readFileSync(path.join(DATA_DIR, `${name}.json`), "utf8"));
    } catch {
      rows = [];
    }
  } else {
    saved.set(name, new Map());
  }
  collections.set(name, rows);
  return rows;
}

function writeFile(name) {
  const file = path.join(DATA_DIR, `${name}.json`);
  const tmp = `${file}.tmp`;
  try {
    fs.writeFileSync(tmp, JSON.stringify(collections.get(name)));
    fs.renameSync(tmp, file);
  } catch (err) {
    console.error(`[store] could not save ${name}:`, err.message);
  }
}

// Write only the records that changed since the last save, and delete the ones that are gone.
async function writeDb(name) {
  const rows = collections.get(name) || [];
  const last = saved.get(name) || new Map();
  const now = new Map();
  const changed = [];
  for (const r of rows) {
    if (!r?.id) continue;
    const json = JSON.stringify(r);
    now.set(r.id, json);
    if (last.get(r.id) !== json) changed.push({ id: r.id, row: r });
  }
  const gone = [...last.keys()].filter((id) => !now.has(id));
  if (!changed.length && !gone.length) return;
  saved.set(name, now); // optimistic; restored below if the write fails
  try {
    await sql.begin(async (tx) => {
      for (const c of changed) {
        await tx`insert into web_associates.records (collection, id, data, updated_at)
          values (${name}, ${c.id}, ${tx.json(c.row)}, now())
          on conflict (collection, id) do update set data = excluded.data, updated_at = now()`;
      }
      if (gone.length) await tx`delete from web_associates.records where collection = ${name} and id = any(${gone})`;
    });
  } catch (err) {
    saved.set(name, last); // these are retried on the next save
    console.error(`[store] could not save ${name}:`, err.message);
    persist(name, 5000);
  }
}

function write(name) {
  timers.delete(name);
  if (!sql) return writeFile(name);
  const p = writeDb(name).finally(() => inflight.delete(p));
  inflight.add(p);
  return p;
}

function persist(name, delay = sql ? 400 : 150) {
  clearTimeout(timers.get(name));
  timers.set(name, setTimeout(() => write(name), delay));
}

/** Write every pending change now (called on shutdown). Returns a promise in database mode. */
export function flushAll() {
  const pending = [];
  for (const [name, t] of timers) {
    clearTimeout(t);
    pending.push(write(name));
  }
  if (!sql) return undefined;
  return Promise.allSettled([...pending, ...inflight]).then(() => sql.end({ timeout: 5 }));
}

export function newId(prefix) {
  return `${prefix}_${crypto.randomBytes(6).toString("hex")}`;
}

export const db = {
  all(name) {
    return load(name);
  },
  get(name, id) {
    return load(name).find((r) => r.id === id) || null;
  },
  find(name, fn) {
    return load(name).filter(fn);
  },
  insert(name, row) {
    load(name).push(row);
    persist(name);
    return row;
  },
  update(name, id, patch) {
    const row = this.get(name, id);
    if (!row) return null;
    Object.assign(row, typeof patch === "function" ? patch(row) || {} : patch);
    persist(name);
    return row;
  },
  touch(name) {
    persist(name);
  },
  remove(name, id) {
    const rows = load(name);
    const i = rows.findIndex((r) => r.id === id);
    if (i >= 0) rows.splice(i, 1);
    persist(name);
    return i >= 0;
  },
  removeWhere(name, fn) {
    const rows = load(name);
    const keep = rows.filter((r) => !fn(r));
    rows.length = 0;
    rows.push(...keep);
    persist(name);
  },
};
