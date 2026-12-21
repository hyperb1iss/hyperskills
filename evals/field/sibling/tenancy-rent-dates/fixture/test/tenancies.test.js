import assert from 'node:assert/strict';
import { test } from 'node:test';

import { open } from './support.js';

test('rent is due on the same day every month, across the new year', async (t) => {
  const send = await open(t);
  const { body } = await send('GET', '/tenancies/open/rent?count=4');
  assert.deepEqual(body, {
    amount: 900,
    due: ['2024-11-15', '2024-12-15', '2025-01-15', '2025-02-15'],
  });
});

test('no rent after the end', async (t) => {
  const send = await open(t);
  const { body } = await send('GET', '/tenancies/done/rent');
  assert.deepEqual(body.due, ['2025-01-01', '2025-02-01', '2025-03-01', '2025-04-01']);
});

test('notice ends the tenancy, once', async (t) => {
  const send = await open(t);
  const first = await send('POST', '/tenancies/open/notice', { given: '2025-05-10' });
  assert.deepEqual(first, { status: 200, body: { ends: '2025-07-10' } });
  const second = await send('POST', '/tenancies/open/notice', { given: '2025-05-11' });
  assert.equal(second.status, 422);
});

test('notice needs a day', async (t) => {
  const send = await open(t);
  assert.equal((await send('POST', '/tenancies/open/notice', { given: 'friday' })).status, 422);
});

test('the deposit is back a month after the end', async (t) => {
  const send = await open(t);
  assert.deepEqual((await send('GET', '/tenancies/done/deposit')).body, { backBy: '2025-05-12' });
  assert.equal((await send('GET', '/tenancies/open/deposit')).status, 422);
});

test('unknown tenancy', async (t) => {
  const send = await open(t);
  assert.equal((await send('GET', '/tenancies/nope/rent')).status, 404);
});
