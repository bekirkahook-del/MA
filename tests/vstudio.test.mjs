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
