export async function updatePrices({ supplier, store, log }, list) {
  let changed = 0;
  for await (const { sku, amount } of priceRows(supplier, list)) {
    if (store.setCost(sku, amount)) changed += 1;
  }
  await store.save();
  log(`prices: ${changed} changed on ${list}`);
  return changed;
}

async function* priceRows(supplier, list) {
  let position;
  for (;;) {
    const { data, next_cursor: following } = await supplier.get('/v1/prices', {
      list,
      limit: 100,
      cursor: position,
    });
    if (!data.length) return;
    yield* data;
    if (!following) return;
    position = following;
  }
}
