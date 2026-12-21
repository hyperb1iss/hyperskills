import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Board } from '../src/board.mjs';

const harbour = (berths) => ({
  calls: 0,
  berthFor(sailing, tide) {
    this.calls += 1;
    return berths[`${sailing.id} ${tide}`];
  },
});

test('shows a berth for each sailing', () => {
  const board = new Board(harbour({ 'a high': 3, 'b high': 5 }));
  board.startDay([
    { id: 'a', time: '07:10', route: 'North Isle' },
    { id: 'b', time: '07:40', route: 'Skerry' },
  ]);
  assert.deepEqual(board.rows('high').map((row) => row.berth), [3, 5]);
});
