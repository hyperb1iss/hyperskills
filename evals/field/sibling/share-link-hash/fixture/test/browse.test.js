import assert from 'node:assert/strict';
import { test } from 'node:test';

import { start } from './support.js';

test('every link on a shelf page opens its file', async () => {
  const { get } = start();
  const { body } = await get('/s/acme');
  const links = [...body.matchAll(/<li><a href="([^"]+)"/g)].map(([, href]) => href);
  assert.equal(links.length, 3);
  for (const link of links) assert.equal((await get(link)).status, 200, link);
});

test('a file that is not there', async () => {
  const { status, body } = await start().get('/s/acme/Nothing.txt');
  assert.equal(status, 404);
  assert.match(body, /no such file/);
});

test('a file from another shelf is not there either', async () => {
  assert.equal((await start().get('/s/acme/Logo.svg')).status, 404);
});

test('download goes to the storage host with the key it gave us', async () => {
  const { status, headers } = await start().get('/download/f-103');
  assert.equal(status, 302);
  assert.equal(
    headers.location.split('&')[0],
    'https://blobs.test/acme/51c2-Invoice%20%23204.pdf?expires=1740909900',
  );
});

test('the feed has the newest file first', async () => {
  const { body } = await start().get('/feeds/acme');
  const ids = [...body.matchAll(/<id>urn:dropshelf:(f-\d+)<\/id>/g)].map(([, id]) => id);
  assert.deepEqual(ids, ['f-103', 'f-102', 'f-101']);
  assert.match(body, /href="https:\/\/dropshelf\.test\/s\/acme\/Welcome\.txt"/);
});
