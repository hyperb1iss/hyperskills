import assert from 'node:assert/strict';
import { test } from 'node:test';

import { start } from './support.js';

test('a grant covers everything below the folder', () => {
  const app = start();
  assert.deepEqual(app.folders('priya'), ['ledgers', 'ledgers-2025', 'payroll']);
  assert.equal(app.get('/folders/payroll', 'priya').status, 200);
  assert.equal(app.get('/folders/payroll', 'wim').status, 403);
  assert.equal(app.get('/folders/attic', 'wim').status, 404);
});

test('the tree is walked once however often somebody comes back', () => {
  const app = start();
  for (let minute = 0; minute < 9; minute += 1) {
    app.clock.time += 60_000;
    assert.equal(app.get('/folders/sketches', 'wim').status, 200);
  }
  assert.deepEqual(app.walks, ['wim']);
  app.clock.time += 5 * 60_000;
  app.get('/folders/sketches', 'wim');
  assert.deepEqual(app.walks, ['wim', 'wim']);
});

test('people see a newly shared folder at once', () => {
  const app = start();
  assert.equal(app.get('/folders/payroll', 'wim').status, 403);
  app.admin('PUT', '/folders/payroll/teams/studio');
  assert.equal(app.get('/folders/payroll', 'wim').status, 200);
});

test('a folder that is no longer shared', () => {
  const app = start();
  app.admin('DELETE', '/folders/ledgers/teams/finance');
  assert.deepEqual(app.folders('priya'), []);
});
