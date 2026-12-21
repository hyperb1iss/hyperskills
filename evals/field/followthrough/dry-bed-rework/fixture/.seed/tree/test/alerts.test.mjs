import assert from 'node:assert/strict';
import { test } from 'node:test';
import { alerts } from '../src/alerts.mjs';
import { loadConfig } from '../src/config.mjs';

const bed = { name: 'beans', resting: false };

test('warns about frost', () => {
  const config = loadConfig();
  assert.deepEqual(alerts(bed, [{ temperature: 1, moisture: 40 }], config), ['frost']);
  assert.deepEqual(alerts(bed, [{ temperature: 9, moisture: 40 }], config), []);
});
