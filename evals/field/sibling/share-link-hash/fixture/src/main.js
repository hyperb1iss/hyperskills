import { readFileSync } from 'node:fs';
import http from 'node:http';

import { createApp } from './app.js';
import { Library } from './library.js';

const {
  PORT = '8060',
  SITE_URL = `http://localhost:${PORT}`,
  STORAGE_URL = 'https://blobs.dropshelf.example',
  STORAGE_SECRET = 'development',
} = process.env;

const handle = createApp({
  library: new Library(JSON.parse(readFileSync(new URL('../data/shelves.json', import.meta.url), 'utf8'))),
  // Outside production the mail goes to the terminal.
  mailer: { send: async (mail) => console.log(mail) },
  notify: (url, payload) =>
    fetch(url, {
      method: 'POST',
      headers: { 'content-type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  site: SITE_URL,
  storage: { url: STORAGE_URL, secret: STORAGE_SECRET },
});

function readForm(type = '', text) {
  return type.startsWith('application/json') ? JSON.parse(text) : Object.fromEntries(new URLSearchParams(text));
}

http
  .createServer(async (request, response) => {
    const text = Buffer.concat(await request.toArray()).toString();
    const form = text ? readForm(request.headers['content-type'], text) : {};
    const { status, headers, body } = await handle(request.method, request.url, form);
    response.writeHead(status, headers).end(body);
  })
  .listen(Number(PORT), () => console.log(`dropshelf on ${SITE_URL}`));
