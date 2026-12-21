const BATCH = 50;

/** Pull every purchase order that changed since the last run. */
export async function importOrders({ supplier, store, log }) {
  const updatedSince = store.state.ordersSeenUntil;
  let newest = updatedSince;
  let imported = 0;
  let next = null;
  let orders;

  do {
    const response = await supplier.get('/v1/orders', {
      updated_since: updatedSince,
      limit: BATCH,
      cursor: next,
    });
    ({ data: orders, next_cursor: next } = response);
    for (const order of orders) {
      store.putOrder({
        id: order.id,
        state: order.state,
        depot: order.depot,
        lines: order.lines.map(({ sku, quantity }) => ({ sku, quantity })),
        updatedAt: order.updated_at,
      });
      if (!newest || order.updated_at > newest) newest = order.updated_at;
    }
    imported += orders.length;
  } while (next && orders.length === BATCH);

  store.state.ordersSeenUntil = newest;
  await store.save();
  log(`orders: ${imported} imported, up to ${newest ?? 'the beginning'}`);
  return imported;
}
