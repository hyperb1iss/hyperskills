import assert from 'node:assert/strict';
import { test } from 'node:test';

import { open } from './support.js';

test('mutes a member', async (t) => {
  const { send, mutes } = await open(t);
  assert.equal((await send('POST', '/members/12/mute', { hours: '24' })).status, 200);
  assert.deepEqual(mutes, [['12', 24]]);
});

test('a member Commons does not know', async (t) => {
  const { send } = await open(t);
  assert.equal((await send('POST', '/members/99/mute', { hours: '24' })).status, 502);
});

test('the record lists removals and mutes', async (t) => {
  const { send } = await open(t);
  await send('POST', '/collect');
  await send('POST', '/reports/r-3/remove', { rule: '4' });
  await send('POST', '/members/12/mute', { hours: '48' });
  assert.deepEqual((await send('GET', '/members/12/record')).body, {
    member: '12',
    removals: [{ message: '103', rule: 4 }],
    mutes: [{ hours: 48, on: '2015-01-01' }],
  });
  assert.deepEqual((await send('GET', '/members/11/record')).body.removals, []);
});
