import assert from 'node:assert/strict';
import { test } from 'node:test';

import { open } from './support.js';

test('collects each flag once', async (t) => {
  const { send, messages } = await open(t);
  assert.deepEqual((await send('POST', '/collect')).body, { collected: 4 });
  assert.deepEqual((await send('POST', '/collect')).body, { collected: 0 });
  messages.set('105', { author: '12', text: 'again', reason: 'spam' });
  assert.deepEqual((await send('POST', '/collect')).body, { collected: 1 });
  const { reports } = (await send('GET', '/reports')).body;
  assert.deepEqual(reports.map(({ message }) => message).sort(), ['101', '102', '103', '104', '105']);
});

test('removes the message and closes the report', async (t) => {
  const { send, messages } = await open(t);
  await send('POST', '/collect');
  const { status, body } = await send('POST', '/reports/r-2/remove', { rule: '4' });
  assert.deepEqual([status, body], [200, { report: 'r-2', state: 'removed' }]);
  assert.equal(messages.has('102'), false);
  assert.equal((await send('GET', '/reports')).body.reports.length, 3);
});

test('a report stays open when Commons says no', async (t) => {
  const { send, messages } = await open(t);
  await send('POST', '/collect');
  messages.delete('103');
  const { status, body } = await send('POST', '/reports/r-3/remove', { rule: '4' });
  assert.deepEqual([status, body], [502, { error: 'no such message' }]);
  assert.equal((await send('GET', '/reports')).body.reports.length, 4);
});

test('says how old a message is', async (t) => {
  const { send, desk } = await open(t);
  const message = String(BigInt(2 * 60 * 60 * 1000) << 22n);
  desk.state.reports.push({ id: 'r-1', message, author: '11', text: '', reason: 'spam', state: 'open' });
  assert.equal((await send('GET', '/reports')).body.reports[0].minutesOld, 60);
});
