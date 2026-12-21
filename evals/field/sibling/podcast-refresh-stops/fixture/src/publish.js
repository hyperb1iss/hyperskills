import { sendJson } from './web.js';

/** Send the directory to the site, one letter at a time, and switch the site over to it. */
export async function publish({ store, siteUrl, today, log }) {
  const letters = Map.groupBy(store.shows, ({ title }) => title[0].toUpperCase());
  for (const [letter, shows] of letters) {
    await sendJson('PUT', new URL(`/draft/${letter}`, siteUrl), {
      shows: shows.map(({ id, title, plays, episodes }) => ({ id, title, plays, episodes })),
    });
  }
  await sendJson('POST', new URL('/switch', siteUrl), { edition: today });
  log(`publish: ${letters.size} letters`);
}
