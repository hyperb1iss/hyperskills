import { once } from 'node:events';

import { createBook } from '../src/book.js';
import { createServer } from '../src/server.js';

/** Serve a small book for one test and return a function that sends requests to it. */
export async function open(t) {
  const book = createBook({
    properties: [
      { id: 'p1', address: '1 Bay Road', boilerSeen: '2025-05-20' },
      { id: 'p2', address: '2 Bay Road', boilerSeen: '2025-05-06' },
      { id: 'p3', address: '3 Bay Road', boilerSeen: '2025-07-01' },
    ],
    tenancies: [
      { id: 'open', property: 'p1', tenant: 'A', began: '2024-11-15', ended: null, rent: 900 },
      { id: 'done', property: 'p2', tenant: 'B', began: '2025-01-01', ended: '2025-04-12', rent: 700 },
    ],
    insurance: { waitMonths: 2 },
  });
  const server = createServer(book).listen(0, '127.0.0.1');
  await once(server, 'listening');
  t.after(() => server.close());

  return async (method, path, body) => {
    const response = await fetch(`http://127.0.0.1:${server.address().port}${path}`, {
      method,
      body: body && JSON.stringify(body),
      headers: { connection: 'close' },
    });
    return { status: response.status, body: await response.json() };
  };
}
