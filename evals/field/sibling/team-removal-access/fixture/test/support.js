import { readFileSync } from 'node:fs';

import { createApp } from '../src/app.js';
import { Database } from '../src/db.js';

/** The app on a copy of the seed data, with a clock to move and a count of tree walks. */
export function start() {
  const db = new Database(
    JSON.parse(readFileSync(new URL('../data/seed.json', import.meta.url), 'utf8')),
  );
  const clock = { time: Date.parse('2025-09-01T08:00:00Z') };
  const walks = [];
  const { foldersOf } = db;
  db.foldersOf = (personId) => {
    walks.push(personId);
    return foldersOf.call(db, personId);
  };
  const { handle } = createApp({ db, now: () => clock.time });
  return {
    clock,
    walks,
    get: (path, me) => handle('GET', path, { me }),
    admin: (method, path, body) => handle(method, path, { me: 'mara', body }),
    folders: (me) => handle('GET', '/folders', { me }).body.folders.map(({ id }) => id),
  };
}
