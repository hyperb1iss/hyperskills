/** Products we carry of which the supplier has fewer than `below` left. */
export async function lowStock({ supplier, store }, below) {
  const levels = await stockLevels(supplier);
  return levels
    .filter(({ sku, available }) => sku in store.state.products && available < below)
    .map(({ sku, available }) => ({ sku, name: store.state.products[sku].name, available }))
    .sort((a, b) => a.available - b.available || a.sku.localeCompare(b.sku));
}

async function stockLevels(supplier, cursor, size = 100) {
  const { data, next_cursor } = await supplier.get('/v1/stock', { limit: size, cursor });
  const last = next_cursor === null || data.length !== size;
  return last ? data : [...data, ...(await stockLevels(supplier, next_cursor, size))];
}
