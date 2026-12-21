import assert from 'node:assert/strict';
import { test } from 'node:test';

import { SITE, fernhouse } from './support.js';

test('water: earliest first, default minutes where a bay has none', async () => {
  assert.deepEqual(await fernhouse('water', SITE), [
    ['05:30', 'b', '12 min'],
    ['06:00', 'a', '20 min'],
    ['07:15', 'c', '12 min'],
  ]);
});

test('mix: strength per bay in steps the pump can do', async () => {
  const bays = [...SITE.bays, { id: 'd', start: '08:00', feed: 1.26 }];
  assert.deepEqual(await fernhouse('mix', { ...SITE, bays }), [
    ['a', '3 ml/l'],
    ['b', '2.5 ml/l'],
    ['c', '2.5 ml/l'],
    ['d', '1.3 ml/l'],
  ]);
});

test('usage: a meter that was never calibrated counts at the nominal rate', async () => {
  const meters = { a: { pulses: 100, litresPerPulse: 0.48 }, c: { pulses: 100, litresPerPulse: 0 } };
  assert.deepEqual(await fernhouse('usage', SITE, { meters }), [
    ['a', '48 l'],
    ['c', '50 l'],
  ]);
});
