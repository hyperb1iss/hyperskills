import assert from 'node:assert/strict';
import { test } from 'node:test';
import { pair } from '../src/pairing/pair.mjs';

const player = (name, points, rating, satOut = false) => ({ name, points, rating, satOut });

test('neighbours in the ranking play each other', () => {
  const { boards } = pair([player('Ada', 1, 1500), player('Bo', 2, 1400), player('Cy', 1, 1600), player('Di', 0, 1700)]);
  assert.deepEqual(boards, [['Bo', 'Cy'], ['Ada', 'Di']]);
});
