const PAGE_SIZE = 100;

export async function syncProducts({ supplier, store, log }) {
  let cursor;
  let seen = 0;
  let added = 0;

  while (true) {
    const page = await supplier.get('/v1/products', { limit: PAGE_SIZE, cursor });
    for (const item of page.data) {
      seen += 1;
      if (store.putProduct(item)) added += 1;
    }
    if (page.data.length < PAGE_SIZE || !page.next_cursor) break;
    cursor = page.next_cursor;
  }

  await store.save();
  log(`products: ${seen} seen, ${added} new`);
  return { seen, added };
}
