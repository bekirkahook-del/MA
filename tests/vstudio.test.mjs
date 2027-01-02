// Video code (social/studio/vstudio): layout, preflight, hearing check, verdict, next-step machine, format picker.
// The checks live in python next to the code; this runs them with the rest of the suite.
import test from 'node:test';
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const file = fileURLToPath(new URL('../social/studio/vstudio/test_vstudio.py', import.meta.url));
const ready = spawnSync('python3', ['-c', 'import PIL, numpy']).status === 0;

test('vstudio python checks', { skip: ready ? false : 'needs python3 with pillow + numpy' }, () => {
  const r = spawnSync('python3', [file], { encoding: 'utf8', timeout: 110000 });
  assert.equal(r.status, 0, r.stderr.slice(-3000));
});

// Living Jake (social/studio/jakerig): the acting, the drawing, and every frame of every rigged still.
const rig = fileURLToPath(new URL('../social/studio/jakerig/test_rig.py', import.meta.url));
const cv = spawnSync('python3', ['-c', 'import PIL, numpy, cv2']).status === 0;

test('living Jake python checks', { skip: cv ? false : 'needs python3 with pillow + numpy + opencv' }, () => {
  const r = spawnSync('python3', [rig], { encoding: 'utf8', timeout: 170000 });
  assert.equal(r.status, 0, r.stderr.slice(-3000));
});

// The motion engine (social/studio/motion), the director's choices and the judge's likeness rule. None needs model files;
// what needs torch skips without it.
for (const [name, path] of [['motion engine', 'motion/test_motion.py'], ['director', 'test_director.py'], ['judge', 'test_shotscore.py']]) {
  test(`${name} python checks`, { skip: ready ? false : 'needs python3 with pillow + numpy' }, () => {
    const r = spawnSync('python3', [fileURLToPath(new URL(`../social/studio/${path}`, import.meta.url))], { encoding: 'utf8', timeout: 110000 });
    assert.equal(r.status, 0, (r.stdout + r.stderr).slice(-1500));
  });
}

// One file with all the video code (Bekir, Dec 21, 2026: "commit the cumulative code into a file called videom8").
const one = fileURLToPath(new URL('../social/studio/videom8.py', import.meta.url));

test('videom8.py holds the same code as the folders', { skip: ready ? false : 'needs python3' }, () => {
  const r = spawnSync('python3', [one, 'check'], { encoding: 'utf8', timeout: 60000 });
  assert.equal(r.status, 0, 'video code changed: run  python3 social/studio/videom8.py pack  and commit it too. ' + (r.stdout + r.stderr).slice(-600));
});
