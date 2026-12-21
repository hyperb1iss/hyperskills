import assert from 'node:assert/strict';
import { test } from 'node:test';
import { groupFare } from '../src/group.mjs';

test('ten riders get the group price', () => {
  assert.equal(groupFare({ zones: 1 }, Array(10).fill({})), 2210);
});
