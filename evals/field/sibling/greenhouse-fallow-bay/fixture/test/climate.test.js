import assert from 'node:assert/strict';
import { test } from 'node:test';

import { SITE, fernhouse } from './support.js';

test('heat: each bay against its own threshold', async () => {
  const probes = { a: { air: 11.5 }, b: { air: 4.9 }, c: { air: 1 } };
  assert.deepEqual(await fernhouse('heat', SITE, { probes }), [
    ['a', 'on'],
    ['b', 'on'],
    ['c', 'off'],
  ]);
});

test('heat: off without a reading', async () => {
  const probes = { a: { air: null, moisture: 30 } };
  assert.deepEqual(await fernhouse('heat', SITE, { probes }), [
    ['a', 'off'],
    ['b', 'off'],
    ['c', 'off'],
  ]);
});

test('dry: driest first, silent probes left out', async () => {
  const probes = { a: { moisture: 14 }, b: { moisture: 6 }, c: { moisture: null } };
  assert.deepEqual(await fernhouse('dry', SITE, { probes }), [
    ['b', '6%'],
    ['a', '14%'],
  ]);
});
