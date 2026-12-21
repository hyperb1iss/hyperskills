import { once } from 'node:events';

import { createCommons } from '../src/commons.js';
import { createDesk } from '../src/desk.js';
import { createServer } from '../src/server.js';

/** A small Commons: messages 101 to 104, members 11 and 12. */
function fakeCommons() {
  const messages = new Map([
    ['101', { author: '11', text: 'first!', reason: 'spam' }],
    ['102', { author: '12', text: 'buy now', reason: 'spam' }],
    ['103', { author: '12', text: 'buy now!', reason: 'spam' }],
    ['104', { author: '11', text: 'go away', reason: 'insult' }],
  ]);
  const mutes = [];
  const answer = (status, body) => Response.json(body, { status });

  const routes = {
    '/flags': ({ searchParams }) => {
      const after = BigInt(searchParams.get('after') ?? 0);
      const flags = [...messages].filter(([id]) => BigInt(id) > after);
      return answer(200, { flags: flags.map(([message, rest]) => ({ message, ...rest })) });
    },
    '/removals': (url, { message, rule }) => {
      if (typeof rule !== 'number') return answer(422, { error: 'rule has to be a number' });
      if (!messages.delete(String(message))) return answer(404, { error: 'no such message' });
      return answer(200, {});
    },
    '/mutes': (url, { member, hours }) => {
      if (typeof hours !== 'number') return answer(422, { error: 'hours has to be a number' });
      if (!['11', '12'].includes(String(member))) return answer(404, { error: 'no such member' });
      mutes.push([String(member), hours]);
      return answer(200, {});
    },
  };
  const fetch = async (target, { body }) => {
    const url = new URL(target);
    return routes[url.pathname](url, body && JSON.parse(body));
  };
  return { messages, mutes, fetch };
}

/** Serve an empty desk for one test. `send` makes a request to it. */
export async function open(t) {
  const { messages, mutes, fetch: answer } = fakeCommons();
  const desk = createDesk({ newest: 0, reports: [], mutes: [] });
  const server = createServer({
    desk,
    commons: createCommons({ url: 'http://commons.test', key: 'k', fetch: answer }),
    now: () => new Date('2015-01-01T03:00:00Z'),
  }).listen(0, '127.0.0.1');
  await once(server, 'listening');
  t.after(() => server.close());

  const send = async (method, path, body) => {
    const response = await fetch(`http://127.0.0.1:${server.address().port}${path}`, {
      method,
      body: body && JSON.stringify(body),
      headers: { connection: 'close' },
    });
    return { status: response.status, body: await response.json() };
  };
  return { send, desk, messages, mutes };
}
