import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { test } from 'node:test';

import { internet } from './support.js';

const item = (id, day) => ({ id, title: `Episode ${id}`, date_published: `${day}T06:00:00Z` });

test('refresh adds the episodes we do not have', async (t) => {
  const { run, show } = await internet(t, {
    pages: {
      '/bees/feed.json': { items: [item('b2', '2025-06-10'), item('b1', '2025-06-03')] },
      '/cafe/feed.json': { items: [item('c1', '2025-06-11')] },
    },
  });
  const known = { id: 'b1', title: 'Kept as it was', published: '2025-06-03' };
  const { after, out } = await run('refresh', { shows: [show('bees', { episodes: [known] }), show('cafe')] });
  assert.deepEqual(after.shows[0].episodes, [
    known,
    { id: 'b2', title: 'Episode b2', published: '2025-06-10' },
  ]);
  assert.equal(after.shows[1].episodes.length, 1);
  assert.match(out, /2 new episodes/);
});

test('covers end up next to the data file', async (t) => {
  const { run, show } = await internet(t, {
    pages: { '/bees/cover.png': 'yellow', '/cafe/cover.png': 'brown' },
  });
  const { directory } = await run('covers', { shows: [show('bees'), show('cafe')] });
  assert.equal(await readFile(join(directory, 'covers', 'cafe.png'), 'utf8'), 'brown');
});

test('plays are replaced by the host\'s total', async (t) => {
  const { run, show } = await internet(t, {
    pages: { '/bees/plays.json': { total: 120 }, '/cafe/plays.json': { total: 7 } },
  });
  const { after, out } = await run('plays', { shows: [show('bees', { plays: 100 }), show('cafe')] });
  assert.deepEqual(after.shows.map(({ plays }) => plays), [120, 7]);
  assert.match(out, /27 more/);
});
