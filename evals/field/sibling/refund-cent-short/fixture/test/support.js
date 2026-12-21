import { readFileSync } from 'node:fs';

import { createProcessor } from '../src/processor.js';
import { createStore } from '../src/store.js';

/** A till on a copy of the sample data, with a processor that says yes to everything. */
export function openTill() {
  const sent = [];
  const fetch = async (url, { body }) => {
    sent.push({ path: new URL(url).pathname, ...JSON.parse(body) });
    return Response.json({ id: `px_${sent.length}` });
  };
  const state = JSON.parse(readFileSync(new URL('../data/till.json', import.meta.url)));
  return {
    sent,
    store: createStore(state),
    processor: createProcessor({ url: 'http://processor.test', key: 'k', fetch }),
    today: () => '2025-08-05',
  };
}
