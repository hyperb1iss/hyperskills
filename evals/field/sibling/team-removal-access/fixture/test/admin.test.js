import assert from 'node:assert/strict';
import { test } from 'node:test';

import { start } from './support.js';

test('only admins manage teams', () => {
  const app = start();
  assert.equal(app.get('/teams/finance', 'jonas').status, 403);
  assert.deepEqual(app.admin('GET', '/teams/finance').body.members, ['Jonas Feld', 'Priya Sand']);
});

test('somebody who is added can get in at once', () => {
  const app = start();
  assert.equal(app.get('/folders/ledgers', 'wim').status, 403);
  app.admin('PUT', '/teams/finance/members/wim');
  assert.equal(app.get('/folders/ledgers', 'wim').status, 200);
});

test('taking somebody off a team', () => {
  const app = start();
  app.admin('DELETE', '/teams/finance/members/jonas');
  assert.deepEqual(app.admin('GET', '/teams/finance').body.members, ['Priya Sand']);
  assert.deepEqual(app.folders('jonas'), ['sketches']);
});

test('renaming a team keeps its members', () => {
  const app = start();
  app.admin('PATCH', '/teams/studio', { name: 'Design studio' });
  assert.deepEqual(app.admin('GET', '/teams/studio').body, {
    id: 'studio',
    name: 'Design studio',
    members: ['Jonas Feld', 'Wim Daal'],
  });
});

test('suspending somebody', () => {
  const app = start();
  app.admin('POST', '/people/wim/suspend');
  assert.deepEqual(app.folders('wim'), []);
  const wim = app.admin('GET', '/people').body.people.find(({ id }) => id === 'wim');
  assert.equal(wim.suspended, true);
});

test('the directory decides who is in the teams it lists', () => {
  const app = start();
  const teams = { finance: ['priya', 'wim'] };
  assert.deepEqual(app.admin('PUT', '/directory', { teams }).body, { joined: 1, left: 1 });
  assert.deepEqual(app.admin('PUT', '/directory', { teams }).body, { joined: 0, left: 0 });
  assert.deepEqual(app.admin('GET', '/teams/studio').body.members, ['Jonas Feld', 'Wim Daal']);
});

test('last seen follows the clock', () => {
  const app = start();
  app.get('/folders', 'wim');
  const wim = app.admin('GET', '/people').body.people.find(({ id }) => id === 'wim');
  assert.equal(wim.lastSeen, '2025-09-01T08:00:00.000Z');
});
