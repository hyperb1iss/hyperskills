import { randomUUID } from 'node:crypto';

import { Problem } from './library.js';

/** Register a file that has been uploaded to the storage host. */
export async function addFile({ library, notify, site, now }, { shelf, path, type, blob }) {
  if (!blob) throw new Problem(400, 'upload the file first');
  const file = library.add({
    id: `f-${randomUUID()}`,
    shelf,
    path,
    type: type ?? 'application/octet-stream',
    added: new Date(now()).toISOString(),
    blob,
  });

  const { webhook } = library.shelf(shelf);
  if (webhook) {
    const { href } = new URL(`s/${shelf}/${path}`, `${site}/`);
    await notify(webhook, { event: 'file.added', shelf, path, type: file.type, url: href });
  }
  return file;
}
