import assert from 'node:assert/strict';
import { test } from 'node:test';

import { lowStock } from '../src/reports/lowStock.js';
import { SupplierError, createSupplier } from '../src/supplier.js';
import { contextFor } from './support.js';

test('lists what we carry, scarcest first', async () => {
  const context = await contextFor({
    '/v1/stock': [
      { sku: 'A', available: 7 },
      { sku: 'B', available: 2 },
      { sku: 'C', available: 40 },
      { sku: 'X', available: 0 },
    ],
  });
  for (const sku of ['A', 'B', 'C']) context.store.putProduct({ sku, name: sku, pack: 1 });
  assert.deepEqual(await lowStock(context, 10), [
    { sku: 'B', name: 'B', available: 2 },
    { sku: 'A', name: 'A', available: 7 },
  ]);
});

test('retries when the supplier is having a moment', async () => {
  const answers = [503, 503, 200];
  const fetch = async () => Response.json({ data: [] }, { status: answers.shift() });
  const supplier = createSupplier({ url: 'http://supplier.test', key: 'k', fetch, pause: 0 });
  assert.deepEqual(await supplier.get('/v1/stock'), { data: [] });
});

test('gives up at once on a bad key', async () => {
  let calls = 0;
  const fetch = async () => {
    calls += 1;
    return Response.json({}, { status: 401 });
  };
  const supplier = createSupplier({ url: 'http://supplier.test', key: 'k', fetch, pause: 0 });
  await assert.rejects(supplier.get('/v1/stock'), SupplierError);
  assert.equal(calls, 1);
});
