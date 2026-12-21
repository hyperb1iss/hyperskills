import assert from 'node:assert/strict';
import { test } from 'node:test';

import { earnedCredit } from '../src/credit.js';
import { payVendors } from '../src/payouts.js';
import { RefundRefused, refund } from '../src/refunds.js';
import { openTill } from './support.js';

test('refund goes to the original charge', async () => {
  const till = openTill();
  const { message } = await refund(till, '4412', { amount: 25, reason: 'damaged' });
  assert.equal(message, 'Refunded $25.00.');
  assert.deepEqual(till.sent, [
    { path: '/refunds', currency: 'usd', charge: 'ch_a2', amount: 2500, reason: 'damaged' },
  ]);
});

test('refunds stop at what was paid', async () => {
  const till = openTill();
  await refund(till, '4412', { amount: 60 });
  await assert.rejects(refund(till, '4412', { amount: 5.5 }), RefundRefused);
  await refund(till, '4412', { amount: 5 });
  await assert.rejects(refund(till, '4413', { amount: 1 }), RefundRefused);
});

test('payouts take our fee off and clear the balance', async () => {
  const till = openTill();
  const [payout, ...others] = await payVendors(till);
  assert.equal(others.length, 0);
  assert.equal(payout.fee, 6.15);
  assert.equal(till.sent[0].amount, 5535);
  assert.deepEqual(await payVendors(till), []);
});

test('credit drops the fraction of a cent on each order', () => {
  const till = openTill();
  const paid = (price) => ({ customer: 'c-90', lines: [{ price, quantity: 1 }], status: 'paid' });
  till.store.state.orders.push(paid(9.95), paid(9.95));
  assert.equal(earnedCredit(till, 'c-90'), 28);
  assert.equal(earnedCredit(till, 'c-31'), 37);
});
