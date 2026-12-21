import http from 'node:http';

import { checkout } from './checkout.js';
import { earnedCredit } from './credit.js';
import { payVendors } from './payouts.js';
import { refund } from './refunds.js';
import { settlementFile } from './settlement.js';

const json = (value) => ({ type: 'application/json', body: JSON.stringify(value) });

const ROUTES = [
  ['POST', /^\/orders\/(\w+)\/checkout$/, async (till, [id]) => json(await checkout(till, id))],
  ['POST', /^\/orders\/(\w+)\/refunds$/, async (till, [id], body) => json(await refund(till, id, body))],
  ['POST', /^\/payouts$/, async (till) => json({ payouts: await payVendors(till) })],
  ['GET', /^\/settlements\/([\d-]+)$/, (till, [day]) => ({ type: 'text/plain', body: settlementFile(till, day) })],
  ['GET', /^\/customers\/([\w-]+)\/credit$/, (till, [id]) => json({ cents: earnedCredit(till, id) })],
];

export function createServer(till) {
  return http.createServer(async (request, response) => {
    try {
      const chunks = await request.toArray();
      const body = chunks.length ? JSON.parse(Buffer.concat(chunks)) : {};
      for (const [method, pattern, handler] of ROUTES) {
        const match = method === request.method && pattern.exec(request.url);
        if (!match) continue;
        const answer = await handler(till, match.slice(1), body);
        response.writeHead(200, { 'content-type': answer.type }).end(answer.body);
        return;
      }
      response.writeHead(404).end();
    } catch (error) {
      if (!error.status) console.error(error);
      response
        .writeHead(error.status ?? 500, { 'content-type': 'application/json' })
        .end(JSON.stringify({ error: error.message }));
    }
  });
}
