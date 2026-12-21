import assert from 'node:assert/strict';
import { test } from 'node:test';

import { start } from './support.js';

test('sharing mails a link', async () => {
  const { mails, post } = start();
  const share = { shelf: 'acme', path: 'contracts/2025/Lease.pdf', to: 'kit@example.com', from: 'Ravi' };
  assert.equal((await post('/shares', share)).status, 200);
  assert.equal(mails[0].subject, 'Ravi shared contracts/2025/Lease.pdf with you');
  assert.match(mails[0].html, /href="https:\/\/dropshelf\.test\/s\/acme\/contracts\/2025\/Lease\.pdf"/);
});

test('sharing a file that is not there', async () => {
  const { mails, post } = start();
  assert.equal((await post('/shares', { shelf: 'acme', path: 'x', to: 'k', from: 'r' })).status, 404);
  assert.equal(mails.length, 0);
});

test('renaming ends on the new page', async () => {
  const { get, post } = start();
  const { status, headers } = await post('/rename', { shelf: 'acme', from: 'Welcome.txt', to: 'Hello.txt ' });
  assert.equal(status, 303);
  assert.equal(headers.location, '/s/acme/Hello.txt');
  assert.equal((await get('/s/acme/Hello.txt')).status, 200);
  assert.equal((await get('/s/acme/Welcome.txt')).status, 404);
});

test('a name can only be used once', async () => {
  const { post } = start();
  const form = { shelf: 'acme', from: 'Welcome.txt', to: 'Invoice #204.pdf' };
  assert.equal((await post('/rename', form)).status, 409);
});

test('new files are announced to the webhook', async () => {
  const { hooks, post } = start();
  const upload = { shelf: 'acme', path: 'Plan.pdf', type: 'application/pdf', blob: 'acme/51c9-Plan.pdf' };
  assert.equal((await post('/files', upload)).status, 201);
  assert.deepEqual(hooks, [
    {
      url: 'https://hooks.acme.example/files',
      payload: {
        event: 'file.added',
        shelf: 'acme',
        path: 'Plan.pdf',
        type: 'application/pdf',
        url: 'https://dropshelf.test/s/acme/Plan.pdf',
      },
    },
  ]);
});

test('shelves without a webhook stay quiet', async () => {
  const { hooks, post } = start();
  await post('/files', { shelf: 'lumen', path: 'Icon.svg', blob: 'lumen/51e0-Icon.svg' });
  assert.equal(hooks.length, 0);
});
