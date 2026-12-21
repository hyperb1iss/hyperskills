import { readFileSync } from 'node:fs';

import { createApp } from '../src/app.js';
import { Library } from '../src/library.js';

export function start() {
  const mails = [];
  const hooks = [];
  const data = JSON.parse(readFileSync(new URL('../data/shelves.json', import.meta.url), 'utf8'));
  const handle = createApp({
    library: new Library(data),
    mailer: { send: async (mail) => mails.push(mail) },
    notify: async (url, payload) => hooks.push({ url, payload }),
    site: 'https://dropshelf.test',
    storage: { url: 'https://blobs.test', secret: 's3cret' },
    now: () => Date.parse('2025-03-02T10:00:00Z'),
  });
  return { mails, hooks, get: (path) => handle('GET', path), post: (path, form) => handle('POST', path, form) };
}
