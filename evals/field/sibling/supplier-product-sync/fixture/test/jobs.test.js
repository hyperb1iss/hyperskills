import assert from 'node:assert/strict';
import { test } from 'node:test';

import { refreshDepots } from '../src/jobs/depots.js';
import { importOrders } from '../src/jobs/orders.js';
import { updatePrices } from '../src/jobs/prices.js';
import { syncProducts } from '../src/jobs/products.js';
import { contextFor, range } from './support.js';

const product = (n) => ({ sku: `P${n}`, name: `Product ${n}`, pack: 6 });

test('products: copies the catalogue and counts what is new', async () => {
  const context = await contextFor({ '/v1/products': range(230, product) });
  assert.deepEqual(await syncProducts(context), { seen: 230, added: 230 });
  assert.deepEqual(await syncProducts(context), { seen: 230, added: 0 });
});

test('products: keeps the cost price we already have', async () => {
  const context = await contextFor({ '/v1/products': [product(1)] });
  context.store.state.products.P1 = { sku: 'P1', name: 'Old name', pack: 6, cost: 4.2 };
  await syncProducts(context);
  assert.deepEqual(context.store.state.products.P1, { ...product(1), cost: 4.2 });
});

test('prices: only touches products we carry', async () => {
  const context = await contextFor({
    '/v1/prices': [{ sku: 'P1', amount: 3.5 }, { sku: 'P9', amount: 8 }],
  });
  context.store.putProduct(product(1));
  assert.equal(await updatePrices(context, 'standard'), 1);
  assert.equal(context.store.state.products.P1.cost, 3.5);
  assert.equal(context.store.state.products.P9, undefined);
});

test('orders: remembers how far it got', async () => {
  const orders = range(60, (n) => ({
    id: `O${n}`,
    state: 'packed',
    depot: 'D1',
    lines: [{ sku: 'P1', quantity: n, note: null }],
    updated_at: `2025-04-01T10:${String(n % 60).padStart(2, '0')}:00Z`,
  }));
  const context = await contextFor({ '/v1/orders': orders });
  assert.equal(await importOrders(context), 60);
  assert.equal(context.store.state.ordersSeenUntil, '2025-04-01T10:59:00Z');
  await importOrders(context);
  assert.match(context.requests.at(-1), /updated_since=2025-04-01T10%3A59/);
});

test('depots: replaces the list, closed ones drop out', async () => {
  const context = await contextFor({
    '/v1/depots': range(45, (n) => ({ code: `D${n}`, town: `Town ${n}`, opened: 2001 })),
  });
  context.store.state.depots = [{ code: 'D99', town: 'Closed' }];
  assert.equal(await refreshDepots(context), 45);
  assert.deepEqual(context.store.state.depots.at(-1), { code: 'D45', town: 'Town 45' });
});
