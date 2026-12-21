import http from 'node:http';

import { collectFlags } from './collect.js';
import { muteMember } from './mute.js';
import { memberRecord } from './record.js';
import { removeMessage } from './remove.js';
import { openReports } from './reports.js';

const ROUTES = [
  ['POST', /^\/collect$/, (gate) => collectFlags(gate)],
  ['GET', /^\/reports$/, (gate) => ({ reports: openReports(gate) })],
  ['POST', /^\/reports\/([\w-]+)\/remove$/, (gate, [id], body) => removeMessage(gate, id, body)],
  ['POST', /^\/members\/(\d+)\/mute$/, (gate, [id], body) => muteMember(gate, id, body)],
  ['GET', /^\/members\/(\d+)\/record$/, (gate, [id]) => memberRecord(gate, id)],
];

export function createServer(gate) {
  return http.createServer(async (request, response) => {
    const send = (status, value) =>
      response.writeHead(status, { 'content-type': 'application/json' }).end(JSON.stringify(value));
    try {
      const chunks = await request.toArray();
      const body = chunks.length ? JSON.parse(Buffer.concat(chunks)) : {};
      for (const [method, pattern, handler] of ROUTES) {
        const match = method === request.method && pattern.exec(request.url);
        if (match) return send(200, await handler(gate, match.slice(1), body));
      }
      send(404, { error: 'not found' });
    } catch (error) {
      if (!error.status) console.error(error);
      send(error.status ?? 500, { error: error.message });
    }
  });
}
