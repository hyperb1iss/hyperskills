#!/usr/bin/env node
import { parseArgs } from 'node:util';

import { refreshDepots } from './jobs/depots.js';
import { importOrders } from './jobs/orders.js';
import { updatePrices } from './jobs/prices.js';
import { syncProducts } from './jobs/products.js';
import { lowStock } from './reports/lowStock.js';
import { openStore } from './store.js';
import { createSupplier } from './supplier.js';

const USAGE = 'usage: stockroom products | prices --list <name> | orders | depots | low-stock --below <n>';

const { values, positionals } = parseArgs({
  allowPositionals: true,
  options: { list: { type: 'string', default: 'standard' }, below: { type: 'string', default: '10' } },
});

const context = {
  supplier: createSupplier({ url: process.env.SUPPLIER_URL, key: process.env.SUPPLIER_KEY }),
  store: await openStore(process.env.STOCKROOM_DATA ?? 'data/stockroom.json'),
  log: (line) => console.log(line),
};

switch (positionals[0]) {
  case 'products':
    await syncProducts(context);
    break;
  case 'prices':
    await updatePrices(context, values.list);
    break;
  case 'orders':
    await importOrders(context);
    break;
  case 'depots':
    await refreshDepots(context);
    break;
  case 'low-stock':
    for (const { sku, name, available } of await lowStock(context, Number(values.below))) {
      console.log(`${sku}\t${available}\t${name}`);
    }
    break;
  default:
    console.error(USAGE);
    process.exitCode = 2;
}
