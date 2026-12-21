import { sendJson } from './web.js';

const WEEK = 7 * 24 * 60 * 60 * 1000;

/** Mail everybody who hasn't had today's digest yet. */
export async function sendDigest({ store, mailUrl, today, log }) {
  const text = digestText(store.shows, new Date(Date.parse(today) - WEEK).toISOString().slice(0, 10));
  if (!text) return log('digest: nothing new this week');

  const waiting = store.subscribers.filter(({ mailed }) => mailed !== today);
  await waiting.reduce(async (previous, subscriber) => {
    await previous;
    await sendJson('POST', mailUrl, { to: subscriber.email, subject: 'New this week', text });
    subscriber.mailed = today;
    await store.save();
  }, Promise.resolve());
  log(`digest: ${waiting.length} mails`);
}

function digestText(shows, since) {
  return shows
    .flatMap((show) =>
      show.episodes
        .filter(({ published }) => published > since)
        .map(({ title }) => `${show.title}: ${title}`),
    )
    .join('\n');
}
