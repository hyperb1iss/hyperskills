import http from 'node:http';

import { claimFrom } from './claims.js';
import { depositDue } from './deposit.js';
import { inspections } from './inspections.js';
import { giveNotice } from './notice.js';
import { rentDays } from './rent.js';

const ROUTES = [
  ['GET', /^\/tenancies\/([\w-]+)\/rent$/, (book, [id], query) => {
    const tenancy = book.tenancy(id);
    return { amount: tenancy.rent, due: rentDays(tenancy, Number(query.get('count') ?? 12)) };
  }],
  ['POST', /^\/tenancies\/([\w-]+)\/notice$/, (book, [id], query, body) => giveNotice(book, id, body)],
  ['GET', /^\/tenancies\/([\w-]+)\/deposit$/, (book, [id]) => depositDue(book.tenancy(id))],
  ['GET', /^\/tenancies\/([\w-]+)\/claim$/, (book, [id], query) => {
    const { rent } = book.tenancy(id);
    return { rent, ...claimFrom(book, query.get('unpaid')) };
  }],
  ['GET', /^\/inspections\/(\d{4}-\d\d)$/, (book, [month]) => ({ visits: inspections(book, month) })],
];

export function createServer(book) {
  return http.createServer(async (request, response) => {
    const send = (status, value) =>
      response.writeHead(status, { 'content-type': 'application/json' }).end(JSON.stringify(value));
    try {
      const url = new URL(request.url, 'http://lodgebook');
      const chunks = await request.toArray();
      const body = chunks.length ? JSON.parse(Buffer.concat(chunks)) : {};
      for (const [method, pattern, handler] of ROUTES) {
        const match = method === request.method && pattern.exec(url.pathname);
        if (match) return send(200, await handler(book, match.slice(1), url.searchParams, body));
      }
      send(404, { error: 'not found' });
    } catch (error) {
      if (!error.status) console.error(error);
      send(error.status ?? 500, { error: error.message });
    }
  });
}
