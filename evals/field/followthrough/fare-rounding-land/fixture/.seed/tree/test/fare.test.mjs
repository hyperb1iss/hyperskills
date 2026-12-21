import assert from 'node:assert/strict';
import { test } from 'node:test';
import { fare } from '../src/fare.mjs';

test('charges per zone', () => {
  assert.equal(fare({ zones: 1 }), 260);
  assert.equal(fare({ zones: 3 }), 390);
});

test('takes a tenth off after a transfer', () => {
  assert.equal(fare({ zones: 1, transfer: true }), 234);
});
