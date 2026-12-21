import { readFile } from 'node:fs/promises';

const SILENT = { air: null, moisture: null };

const readJson = async (file) => JSON.parse(await readFile(file, 'utf8'));

/** Put the site file and the readings together. */
export async function readHouse(siteFile, readingsFile) {
  return createHouse(await readJson(siteFile), await readJson(readingsFile));
}

export function createHouse({ defaults, dryBelow, bays }, { probes = {}, meters = {} } = {}) {
  return {
    defaults,
    dryBelow,
    bays,
    probe: (id) => probes[id] ?? SILENT,
    meter: (id) => meters[id],
  };
}
