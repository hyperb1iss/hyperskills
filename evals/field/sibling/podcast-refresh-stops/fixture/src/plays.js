import { getJson } from './web.js';

/** Bring the play counts up to date; the site sorts by them. */
export async function countPlays({ store, log }) {
  let gained = 0;
  for await (const [show, total] of totals(store.shows)) {
    gained += total - show.plays;
    show.plays = total;
  }
  await store.save();
  log(`plays: ${gained} more`);
}

async function* totals(shows) {
  for (const show of shows) {
    const { total } = await getJson(show.stats);
    yield [show, total];
  }
}
