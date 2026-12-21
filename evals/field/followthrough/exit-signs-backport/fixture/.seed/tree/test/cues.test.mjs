import assert from 'node:assert/strict';
import { test } from 'node:test';
import { blackout, fade } from '../lib/cues.mjs';

test('half way through a fade', () => {
  assert.deepEqual(fade({ 1: 0, 3: 80 }, { 1: 100, 3: 0 }, 0.5), { 1: 50, 3: 40 });
});

test('everything goes dark', () => {
  assert.deepEqual(blackout({ 1: 80, 3: 20 }), { 1: 0, 3: 0 });
});
