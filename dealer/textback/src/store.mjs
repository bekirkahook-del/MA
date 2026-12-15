// Tiny JSON-file store: one thread per phone number, plus queued texts.
import fs from "node:fs";
import path from "node:path";

const KEEP = 30; // messages kept per thread

export function createStore(file) {
  let db = { threads: {}, pending: [] };
  if (file && fs.existsSync(file)) {
    try { db = JSON.parse(fs.readFileSync(file, "utf8")); } catch { /* start fresh */ }
  }
  db.threads ||= {};
  db.pending ||= [];

  function save() {
    if (!file) return;
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file + ".tmp", JSON.stringify(db, null, 2));
    fs.renameSync(file + ".tmp", file);
  }

  function thread(phone) {
    return (db.threads[phone] ||= { messages: [], optOut: false, lastMissedText: 0, info: {} });
  }

  return {
    thread,
    add(phone, role, text) {
      const t = thread(phone);
      t.messages.push({ role, text, at: Date.now() });
      if (t.messages.length > KEEP) t.messages = t.messages.slice(-KEEP);
      save();
    },
    setInfo(phone, info) { Object.assign(thread(phone).info, info); save(); },
    optOut(phone, value = true) { thread(phone).optOut = value; save(); },
    markMissed(phone, at = Date.now()) { thread(phone).lastMissedText = at; save(); },
    queue(item) { db.pending.push(item); save(); },
    takePending() { const p = db.pending; db.pending = []; save(); return p; },
    all() { return db; },
  };
}
