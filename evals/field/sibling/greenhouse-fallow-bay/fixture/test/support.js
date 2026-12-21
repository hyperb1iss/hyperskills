import { execFile } from 'node:child_process';
import { mkdtemp, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { promisify } from 'node:util';

const CLI = fileURLToPath(new URL('../src/cli.js', import.meta.url));

/** Run a command on the given files and return its lines, split at the tabs. */
export async function fernhouse(command, site, readings = {}) {
  const directory = await mkdtemp(join(tmpdir(), 'fernhouse-'));
  const env = {
    ...process.env,
    FERNHOUSE_SITE: join(directory, 'site.json'),
    FERNHOUSE_READINGS: join(directory, 'readings.json'),
  };
  await writeFile(env.FERNHOUSE_SITE, JSON.stringify(site));
  await writeFile(env.FERNHOUSE_READINGS, JSON.stringify(readings));
  const { stdout } = await promisify(execFile)(process.execPath, [CLI, command], { env });
  return stdout.split('\n').filter(Boolean).map((line) => line.split('\t'));
}

export const SITE = {
  defaults: { minutes: 12, feed: 2.5, heatBelow: 5 },
  dryBelow: 15,
  bays: [
    { id: 'a', start: '06:00', minutes: 20, feed: 3, heatBelow: 12 },
    { id: 'b', start: '05:30', feed: null },
    { id: 'c', start: '07:15', minutes: null, heatBelow: -2 },
  ],
};
