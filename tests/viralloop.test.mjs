// The viral loop (Dec 27, 2026): list photo posts pass a gate, and the scoreboard never revives the scrapped Jake series.
import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdtempSync, writeFileSync, readFileSync, readdirSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const py = ['python3', 'python'].find(p => spawnSync(p, ['-c', '1']).status === 0);
const run = (args, env = {}) => spawnSync(py, args, { encoding: 'utf8', env: { ...process.env, PYTHONIOENCODING: 'utf-8', ...env } });
const dir = mkdtempSync(join(tmpdir(), 'viral-'));
const good = { format: 'list', hook: 'BEST BIG TEN BUSINESS SCHOOLS', source: 'x https://example.com', sourceLine: 'x', caption: 'Every school, ranked.\n\n#a #b #c', rows: Array.from({ length: 8 }, (_, i) => ({ name: 'S' + i, cells: ['1'] })) };
const gate = d => { const f = join(dir, 's.json'); writeFileSync(f, JSON.stringify(d)); return run(['social/studio/copygate.py', '--list', f]); };

test('list gate: good list passes, bad ones fail', () => {
  assert.equal(gate(good).status, 0);
  for (const bad of [{ hook: 'Best schools' }, { rows: good.rows.slice(0, 5) }, { source: 'trust me' }, { caption: good.caption + ' mnaprep.com' }, { rows: good.rows.map(r => ({ ...r, cells: ['est. 5%'] })) }])
    assert.notEqual(gate({ ...good, ...bad }).status, 0, JSON.stringify(bad));
});

test('every list already made still passes the gate', () => {
  for (const d of readdirSync('social/list')) for (const f of readdirSync(join('social/list', d)).filter(f => f.endsWith('.json')))
    assert.equal(run(['social/studio/copygate.py', '--list', join('social/list', d, f)]).status, 0, f);
});

test('scoreboard: ranks formats, keeps missing numbers missing, never revives the Jake series', () => {
  const env = { VIRAL_DATA: join(dir, 'd.json'), VIRAL_DOC: join(dir, 'V.md') };
  writeFileSync(env.VIRAL_DOC, 'top\n<!-- SCOREBOARD:START -->\nold\n<!-- SCOREBOARD:END -->\nbottom\n');
  const day = n => new Date(Date.now() - n * 864e5).toISOString().replace(/[-:T]/g, '').slice(0, 14);
  const rows = [];
  for (let i = 0; i < 5; i++) rows.push([day(5 + i), 'Part ' + (i + 1) + ': nature documentary', 9000, 'VIDEO', null], [day(5.3 + i), 'Best Big Ten business schools, ranked #a', 5000, 'PHOTO', 3], [day(5.6 + i), 'Study tip carousel', 100, 'PHOTO', 0]);
  const raw = join(dir, 'raw.txt'); writeFileSync(raw, 'note ' + JSON.stringify({ headers: [{ columns: ['TKPO02', 'TKPO05', 'TKPO07', 'TKPO22', 'TKPO23'] }], rows }));
  assert.equal(run(['social/godsquad/viral.py', 'add', 'tiktok', raw], env).status, 0);
  assert.match(run(['social/godsquad/viral.py', 'add', 'tiktok', raw], env).stdout, / 0 new/);
  const db = JSON.parse(readFileSync(env.VIRAL_DATA, 'utf8'));
  assert.equal(db.posts.length, 15); assert.ok(!('saves' in db.posts.find(p => /Part/.test(p.cap))));
  assert.equal(run(['social/godsquad/viral.py', 'report'], env).status, 0);
  const doc = readFileSync(env.VIRAL_DOC, 'utf8');
  assert.match(doc, /^top\n/); assert.match(doc, /bottom\n$/); assert.doesNotMatch(doc, /\nold\n/);
  assert.match(doc, /jake analyst series .*SCRAPPED by Bekir/); assert.doesNotMatch(doc, /jake analyst series .*MAKE MORE/);
  assert.equal(run(['social/godsquad/viral.py', 'check'], env).status, 0);
});

test('fmt: "retained earnings" and "M&A Prep" are not market news; tool videos are site pitches', () => {
  const py = `import sys; sys.path.insert(0, 'social/godsquad'); import viral
f = lambda c, k='VIDEO': viral.fmt({'net': 'tiktok', 't': '20261227160000', 'kind': k, 'cap': c})
assert f("Your 3 statements don't tie. net income -> retained earnings", 'PHOTO') == 'study-tip carousel', f("x retained earnings", 'PHOTO')
assert f("Class of 2029. M&A Prep's recruiting timeline calculator: type your grad year") == 'ad / site pitch'
assert f('Nvidia earnings beat. Stock up') == 'market news video'
assert f('Biggest M&A deal of the year') == 'market news video'`;
  assert.equal(run(['-c', py]).status, 0);
});
