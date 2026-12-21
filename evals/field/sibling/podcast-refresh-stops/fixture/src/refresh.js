import { getJson } from './web.js';

/** Add the episodes we don't have yet. */
export async function refresh({ store, log }) {
  let added = 0;
  for (const show of store.shows) {
    const { items } = await getJson(show.feed);
    const known = new Set(show.episodes.map(({ id }) => id));
    for (const { id, title, date_published: published } of items) {
      if (known.has(id)) continue;
      show.episodes.push({ id, title, published: published.slice(0, 10) });
      added += 1;
    }
  }
  await store.save();
  log(`refresh: ${added} new episodes`);
}
