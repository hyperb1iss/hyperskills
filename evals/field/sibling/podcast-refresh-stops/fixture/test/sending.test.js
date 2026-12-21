import assert from 'node:assert/strict';
import { test } from 'node:test';

import { internet } from './support.js';

const episodes = [
  { id: 'b1', title: 'Old', published: '2025-05-30' },
  { id: 'b2', title: 'New', published: '2025-06-10' },
];

test('digest goes to everybody who has not had it', async (t) => {
  const { run, received, show } = await internet(t);
  const subscribers = [
    { email: 'a@example.net', mailed: '2025-06-06' },
    { email: 'b@example.net', mailed: '2025-06-13' },
    { email: 'c@example.net', mailed: null },
  ];
  const { after } = await run('digest', { shows: [show('bees', { episodes })], subscribers });
  assert.deepEqual(received.map(({ body }) => [body.to, body.text]), [
    ['a@example.net', 'bees: New'],
    ['c@example.net', 'bees: New'],
  ]);
  assert.deepEqual(after.subscribers.map(({ mailed }) => mailed), Array(3).fill('2025-06-13'));
});

test('no digest in a quiet week', async (t) => {
  const { run, received, show } = await internet(t);
  await run('digest', { shows: [show('bees')], subscribers: [{ email: 'a@example.net', mailed: null }] });
  assert.equal(received.length, 0);
});

test('publish sends every letter and then switches', async (t) => {
  const { run, received, show } = await internet(t);
  const { code } = await run('publish', { shows: [show('bees'), show('cafe'), show('birds')] });
  assert.equal(code, 0);
  assert.deepEqual(received.map(({ to }) => to), ['PUT /draft/B', 'PUT /draft/C', 'POST /switch']);
  assert.deepEqual(received[0].body.shows.map(({ id }) => id), ['bees', 'birds']);
});

test('publish does not switch to half a directory', async (t) => {
  const { run, received, show } = await internet(t, { refusals: { '/draft/B': 500 } });
  const { code } = await run('publish', { shows: [show('bees'), show('cafe')] });
  assert.equal(code, 1);
  assert.equal(received.some(({ to }) => to === 'POST /switch'), false);
});
