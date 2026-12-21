import { getBytes } from './web.js';

export async function fetchCovers({ store, log }) {
  const images = await Promise.all(store.shows.map(({ cover }) => getBytes(cover)));
  for (const [index, { id }] of store.shows.entries()) {
    await store.saveCover(id, images[index]);
  }
  log(`covers: ${images.length} fetched`);
}
