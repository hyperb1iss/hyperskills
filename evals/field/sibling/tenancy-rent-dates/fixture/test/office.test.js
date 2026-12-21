import assert from 'node:assert/strict';
import { test } from 'node:test';

import { open } from './support.js';

test('boiler visits for a month, earliest first', async (t) => {
  const send = await open(t);
  const { body } = await send('GET', '/inspections/2025-11');
  assert.deepEqual(body.visits.map(({ property, due }) => [property, due]), [
    ['p2', '2025-11-06'],
    ['p1', '2025-11-20'],
  ]);
  const january = await send('GET', '/inspections/2026-01');
  assert.deepEqual(january.body.visits.map(({ due }) => due), ['2026-01-01']);
});

test('the insurer takes a claim after two of its months', async (t) => {
  const send = await open(t);
  const { body } = await send('GET', '/tenancies/open/claim?unpaid=2025-05-15');
  assert.deepEqual(body, { rent: 900, from: '2025-07-14' });
});
