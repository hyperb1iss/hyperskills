import { mkdir, readFile, rename, writeFile } from 'node:fs/promises';
import { dirname } from 'node:path';

const EMPTY = { products: {}, orders: {}, depots: [], ordersSeenUntil: null };

export async function openStore(file) {
  let state;
  try {
    state = { ...structuredClone(EMPTY), ...JSON.parse(await readFile(file, 'utf8')) };
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
    state = structuredClone(EMPTY);
  }

  return {
    state,
    putProduct({ sku, name, pack }) {
      const known = state.products[sku];
      state.products[sku] = { cost: null, ...known, sku, name, pack };
      return known === undefined;
    },
    setCost(sku, cost) {
      const product = state.products[sku];
      if (!product || product.cost === cost) return false;
      product.cost = cost;
      return true;
    },
    putOrder(order) {
      state.orders[order.id] = order;
    },
    async save() {
      await mkdir(dirname(file), { recursive: true });
      await writeFile(`${file}.tmp`, JSON.stringify(state, null, 2));
      await rename(`${file}.tmp`, file);
    },
  };
}
