import { mkdtemp } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

import { openStore } from '../src/store.js';
import { createSupplier } from '../src/supplier.js';

/** A stand-in for the supplier that serves the given lists. */
export function fakeSupplier(lists) {
  const requests = [];
  const fetch = async (target) => {
    const { pathname, searchParams } = new URL(target);
    requests.push(`${pathname}${new URL(target).search}`);
    const rows = lists[pathname];
    if (!rows) return Response.json({ error: 'not found' }, { status: 404 });
    const limit = Number(searchParams.get('limit'));
    if (pathname === '/v1/depots') {
      const offset = Number(searchParams.get('offset') ?? 0);
      return Response.json({ data: rows.slice(offset, offset + limit) });
    }
    const start = Number((searchParams.get('cursor') ?? 'c_0').slice(2));
    const end = start + limit;
    return Response.json({
      data: rows.slice(start, end),
      next_cursor: end < rows.length ? `c_${end}` : null,
    });
  };
  return { requests, client: createSupplier({ url: 'http://supplier.test', key: 'k', fetch, pause: 0 }) };
}

export async function contextFor(lists) {
  const { client, requests } = fakeSupplier(lists);
  const directory = await mkdtemp(join(tmpdir(), 'stockroom-'));
  const store = await openStore(join(directory, 'state.json'));
  return { supplier: client, store, log: () => {}, requests };
}

export const range = (count, make) => Array.from({ length: count }, (_, index) => make(index + 1));
