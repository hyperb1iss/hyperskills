import assert from 'node:assert/strict';
import { test } from 'node:test';

import { checkout } from '../src/checkout.js';
import { settlementFile } from '../src/settlement.js';
import { openTill } from './support.js';

test('checkout charges goods and shipping', async () => {
  const till = openTill();
  const receipt = await checkout(till, '4413');
  assert.equal(receipt.message, 'Thanks! We charged $15.00.');
  assert.deepEqual(till.sent, [
    { path: '/charges', currency: 'usd', amount: 1500, reference: 'order 4413' },
  ]);
  assert.equal(till.store.order('4413').paidOn, '2025-08-05');
});

test('checkout does not charge twice', async () => {
  const till = openTill();
  assert.deepEqual(await checkout(till, '4410'), { order: '4410', charge: 'ch_a1' });
  assert.equal(till.sent.length, 0);
});

test('settlement file has a line per order and a trailer', () => {
  assert.equal(
    settlementFile(openTill(), '2025-08-04'),
    'D0000000044100000002500\nD0000000044120000006500\nT000002000000009000\n',
  );
});

test('settlement file for a day without orders', () => {
  assert.equal(settlementFile(openTill(), '2025-08-03'), 'T000000000000000000\n');
});
