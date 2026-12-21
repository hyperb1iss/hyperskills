set -e
# Walking the cursor moves into the client; the jobs only see entries.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("src") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("supplier.js", ("  return { get };\n", '''  /** Every entry of a cursor list, however the supplier has filled its pages. */
  async function* entries(path, params = {}) {
    let cursor;
    do {
      const page = await get(path, { limit: 100, ...params, cursor });
      yield* page.data;
      cursor = page.next_cursor;
    } while (cursor);
  }

  return { get, entries };
'''))
swap("jobs/products.js", ("const PAGE_SIZE = 100;\n\n", ""), ("  let cursor;\n", ""), ('''  while (true) {
    const page = await supplier.get('/v1/products', { limit: PAGE_SIZE, cursor });
    for (const item of page.data) {
      seen += 1;
      if (store.putProduct(item)) added += 1;
    }
    if (page.data.length < PAGE_SIZE || !page.next_cursor) break;
    cursor = page.next_cursor;
  }
''', '''  for await (const item of supplier.entries('/v1/products')) {
    seen += 1;
    if (store.putProduct(item)) added += 1;
  }
'''))
swap("jobs/orders.js", ("  let next = null;\n  let orders;\n", ""), ('''  do {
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
''', '''  const changed = supplier.entries('/v1/orders', { updated_since: updatedSince, limit: BATCH });
  for await (const order of changed) {
    store.putOrder({
      id: order.id,
      state: order.state,
      depot: order.depot,
      lines: order.lines.map(({ sku, quantity }) => ({ sku, quantity })),
      updatedAt: order.updated_at,
    });
    if (!newest || order.updated_at > newest) newest = order.updated_at;
    imported += 1;
  }
'''))
text = Path("src/jobs/prices.js").read_text()
text = text[:text.index("\nasync function* priceRows")].replace("priceRows(supplier, list)", "supplier.entries('/v1/prices', { list })")
Path("src/jobs/prices.js").write_text(text)
text = Path("src/reports/lowStock.js").read_text()
text = text[:text.index("\nasync function stockLevels")].replace("await stockLevels(supplier)", "await Array.fromAsync(supplier.entries('/v1/stock'))")
Path("src/reports/lowStock.js").write_text(text)
PY
