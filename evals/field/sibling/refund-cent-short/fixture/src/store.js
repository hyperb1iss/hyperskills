import { readFile, rename, writeFile } from 'node:fs/promises';

export class NotFound extends Error {
  status = 404;
}

export async function openStore(file) {
  const state = JSON.parse(await readFile(file, 'utf8'));
  return createStore(state, async () => {
    await writeFile(`${file}.tmp`, `${JSON.stringify(state, null, 2)}\n`);
    await rename(`${file}.tmp`, file);
  });
}

export function createStore(state, save = async () => {}) {
  return {
    state,
    save,
    order(id) {
      const order = state.orders.find((candidate) => candidate.id === id);
      if (!order) throw new NotFound(`no order ${id}`);
      return order;
    },
    refundsFor(orderId) {
      return state.refunds.filter((refund) => refund.order === orderId);
    },
    paidOrders(match) {
      return state.orders.filter(
        (order) =>
          order.status === 'paid' &&
          Object.entries(match).every(([field, value]) => order[field] === value),
      );
    },
  };
}
