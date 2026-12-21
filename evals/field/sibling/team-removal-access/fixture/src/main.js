import { readFileSync } from 'node:fs';
import http from 'node:http';

import { createApp } from './app.js';
import { Database } from './db.js';

const seed = JSON.parse(readFileSync(new URL('../data/seed.json', import.meta.url), 'utf8'));
const app = createApp({ db: new Database(seed) });

http
  .createServer(async (request, response) => {
    const chunks = await request.toArray();
    const body = chunks.length ? JSON.parse(Buffer.concat(chunks)) : undefined;
    const answer = app.handle(request.method, request.url, { me: request.headers['x-person'], body });
    response
      .writeHead(answer.status, { 'content-type': 'application/json' })
      .end(JSON.stringify(answer.body));
  })
  .listen(Number(process.env.PORT ?? 8070));
