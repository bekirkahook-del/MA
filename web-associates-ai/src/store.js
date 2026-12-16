// Tiny JSON-file data store. Each collection lives in data/<name>.json,
// is held in memory, and is written back (debounced) after every change.
// Good for an agency running dozens of client bots; swap for Postgres later
// by re-implementing these few functions.
import fs from "node:fs";
import path from "node:path";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";

const DATA_DIR = process.env.DATA_DIR
  ? path.resolve(process.env.DATA_DIR)
  : path.join(path.dirname(fileURLToPath(import.meta.url)), "..", "data");
fs.mkdirSync(DATA_DIR, { recursive: true });

const collections = new Map();
const timers = new Map();

function load(name) {
  if (collections.has(name)) return collections.get(name);
  const file = path.join(DATA_DIR, `${name}.json`);
  let rows = [];
  try {
    rows = JSON.parse(fs.readFileSync(file, "utf8"));
  } catch {
    rows = [];
  }
  collections.set(name, rows);
  return rows;
}

function write(name) {
  timers.delete(name);
  const file = path.join(DATA_DIR, `${name}.json`);
  const tmp = `${file}.tmp`;
  try {
    fs.writeFileSync(tmp, JSON.stringify(collections.get(name)));
    fs.renameSync(tmp, file);
  } catch (err) {
    console.error(`[store] could not save ${name}:`, err.message);
  }
}

function persist(name) {
  clearTimeout(timers.get(name));
  timers.set(name, setTimeout(() => write(name), 150));
}

/** Write every pending change to disk now (called on shutdown). */
export function flushAll() {
  for (const [name, t] of timers) {
    clearTimeout(t);
    write(name);
  }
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
