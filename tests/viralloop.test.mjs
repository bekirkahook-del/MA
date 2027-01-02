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

test('list gate: a top 5 only when Bekir asked, and M&A Prep on a list is always signed by us', () => {
  const five = { ...good, askedTop5: true, rows: good.rows.slice(0, 5) }, ours = { ...five, rows: [{ name: 'M&A Prep', cells: ['$0'] }, ...good.rows.slice(0, 4)] };
  assert.equal(gate(five).status, 0);
  assert.notEqual(gate({ ...five, rows: good.rows.slice(0, 4) }).status, 0);
  assert.equal(gate({ ...ours, ownBrand: true, handle: '@mnaprep' }).status, 0);
  for (const miss of [{}, { ownBrand: true }, { handle: '@mnaprep' }]) assert.notEqual(gate({ ...ours, ...miss }).status, 0, JSON.stringify(miss));
});

test('our top 50 (YASR): 50 schools, Penn first, every logo there, no other ranking named', () => {
  const r = run(['-c', `import sys,json,os; sys.path.insert(0,'social/gen'); import mklists as m
d=m.LISTS['list-ourtop50']; R=d['rows']
assert len(R)==50 and R[0]['name']=='Penn' and [r['rank'] for r in R]==list(range(1,51)) and len({r['name'] for r in R})==50
assert all(os.path.exists('social/gen/logos/'+r['logo']+'.png') for r in R)
assert sum(int(x['rank'][:-1]) for x in d['why']['rows'])==100
assert not any(w in json.dumps(d).lower() for w in ('u.s. news','poets','princeton review','niche'))`]);
  assert.equal(r.status, 0, r.stderr);
});

test('million-formula top 25 + octagons: right count, same order, every logo there, no broken numbers', () => {
  const r = run(['-c', `import sys,os; sys.path.insert(0,'social/gen'); import mklists as m
L,O=m.LISTS['list-millions25'],m.LISTS['list-octagon25']; q=m.mil
assert len(m.F22)==22 and int(q[0]['formulas'])==2**22-1
assert not {'women','men','ftprof'} & {f[0] for f in m.F22}
assert [r['rank'] for r in L['rows']]==list(range(1,26)) and [float(r['avg_finish']) for r in q]==sorted(float(r['avg_finish']) for r in q)
assert [r['name'] for r in O['rows']]==[r['name'] for r in L['rows']][::-1]
assert all(os.path.exists('social/gen/logos/'+r['logo']+'.png') for r in L['rows'])
assert all(len(r['cells'])==len(r['place'])==len(O['axes'])==8 and all(1<=p<=25 for p in r['place']) for r in O['rows'])
assert all(any(r['place'][i]==1 for r in O['rows']) for i in range(8))`]);
  assert.equal(r.status, 0, r.stderr);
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

test('the 25 one-school posts and the bank post', () => {
  const r = run(['-c', `
import sys,os,re; sys.path.insert(0,'social/gen'); import mklists as m
P=[m.LISTS['school-%02d'%i] for i in range(25,0,-1)]; L=m.LISTS['list-millions25']['rows']
assert [p['school']['rank'] for p in P]==list(range(25,0,-1))
assert [p['school']['logo'] for p in P]==[r['logo'] for r in L][::-1]
for p in P:
    c=p['caption']; assert p['rows'][0]['name'] in c and not re.search('#[0-9]',c), c
    assert len(p['rows'])==1 and len(p['rows'][0]['place'])==8 and p['of']==25
B=m.LISTS['list-bankhire']['rows']; assert len(B)>=8
for r in B:
    assert len(r['cells'])==3 and any('JPMorgan' in c['name'] for c in r['cells']), r['name']
    assert all(os.path.exists('social/gen/logos/'+c['logo']+'.png') for c in r['cells']+[r]), r['name']
    assert 'order only' not in r['sub'] or not any(c.get('n') for c in r['cells']), r['name']`]);
  assert.equal(r.status, 0, r.stderr);
  const one = JSON.parse(readFileSync('social/list/top25/school-25.json', 'utf8'));
  assert.equal(gate(one).status, 0);
  assert.notEqual(gate({ ...one, of: 0 }).status, 0);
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

test('fmt: a pay ladder "ranked" is a pay video; a Harvard admit-rate list is a list', () => {
  const py = `import sys; sys.path.insert(0, 'social/godsquad'); import viral
f = lambda c, k='VIDEO': viral.fmt({'net': 'tiktok', 't': '20261230010000', 'kind': k, 'cap': c})
assert f('Banker pay at every level, ranked: guess the top? Total pay (salary + bonus)') == 'pay video'
assert f('Big Ten or SEC: who has more business schools in the U.S. News top 24?') == 'school RANKED video'
assert f('Seven finance programs that take a smaller share of applicants than Harvard. #internship', 'PHOTO') == 'LIST photo post'`;
  assert.equal(run(['-c', py]).status, 0);
});

test('fmt: state pay map and "top 5 sites" are lists; BlueChip store posts are kept apart', () => {
  const py = `import sys; sys.path.insert(0, 'social/godsquad'); import viral
f = lambda c, k='PHOTO': viral.fmt({'net': 'tiktok', 't': '20261231010000', 'kind': k, 'cap': c})
assert f('The best paying finance program in every state, 1 year out. Only 5 break $100K. #financemajor #businessschool') == 'LIST photo post', f('x every state')
assert f('Top 5 high finance prep sites, cheapest first. Which one did you actually use?') == 'LIST photo post'
assert f('He bought the dip. The dip kept going #financetok #tiktokshopfinds', 'VIDEO') == 'store post (BlueChip, not ours)'`;
  assert.equal(run(['-c', py]).status, 0);
});

test('fmt: "Part 2:" list is not the Jake series; a pay-at-every-level list is a list', () => {
  const py = `import sys; sys.path.insert(0, 'social/godsquad'); import viral
f = lambda c, k='PHOTO': viral.fmt({'net': 'tiktok', 't': '20270101030000', 'kind': k, 'cap': c})
assert f('Part 2: the business schools ranked 51 to 100 in the U.S. Did yours make it?') == 'LIST photo post'
assert f('What investment bankers make at every level, from first job to managing director.') == 'LIST photo post'
assert f('Part 9 · a nature documentary: Fire drill', 'VIDEO') == 'jake analyst series'`;
  assert.equal(run(['-c', py]).status, 0);
});
