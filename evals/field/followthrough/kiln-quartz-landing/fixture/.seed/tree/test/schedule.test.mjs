import assert from 'node:assert/strict';
import { test } from 'node:test';
import { duration, schedule } from '../src/schedule.mjs';

test('holds at the top', () => {
  const segments = schedule({ top: 500, rate: 120, hold: 15 });
  assert.deepEqual(segments[1], { to: 500, minutes: 15 });
});

test('adds up how long the kiln is busy', () => {
  assert.equal(duration([{ to: 120, rate: 100 }, { to: 120, minutes: 30 }, { to: 40, rate: 160 }]), 120);
});
