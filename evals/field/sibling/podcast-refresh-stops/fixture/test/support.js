import { execFile } from 'node:child_process';
import { once } from 'node:events';
import { mkdtemp, readFile, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const CLI = fileURLToPath(new URL('../src/cli.js', import.meta.url));

/**
 * The internet, for one test: answers GETs from `pages`, and everything else with the
 * status in `refusals` or 200. `run` runs a command against it.
 */
export async function internet(t, { pages = {}, refusals = {} } = {}) {
  const received = [];
  const server = createServer(async (request, response) => {
    if (request.method === 'GET') {
      const page = pages[request.url];
      response.writeHead(page === undefined ? 404 : 200);
      return response.end(typeof page === 'string' ? page : JSON.stringify(page));
    }
    const body = JSON.parse(Buffer.concat(await request.toArray()));
    received.push({ to: `${request.method} ${request.url}`, body });
    response.writeHead(refusals[request.url] ?? 200).end('{}');
  }).listen(0, '127.0.0.1');
  await once(server, 'listening');
  t.after(() => server.close());

  const origin = `http://127.0.0.1:${server.address().port}`;
  const directory = await mkdtemp(join(tmpdir(), 'earshot-'));
  const file = join(directory, 'earshot.json');
  const show = (id, extra = {}) => ({
    id,
    title: id,
    feed: `${origin}/${id}/feed.json`,
    cover: `${origin}/${id}/cover.png`,
    stats: `${origin}/${id}/plays.json`,
    plays: 0,
    episodes: [],
    ...extra,
  });

  const run = (command, state) =>
    new Promise((resolve, reject) => {
      const env = { ...process.env, EARSHOT_DATA: file, MAIL_URL: `${origin}/mail`, SITE_URL: origin, TODAY: '2025-06-13' };
      writeFile(file, JSON.stringify({ shows: [], subscribers: [], ...state })).then(() =>
        execFile(process.execPath, [CLI, command], { env }, async (error, stdout, stderr) => {
          try {
            const after = JSON.parse(await readFile(file, 'utf8'));
            resolve({ code: error?.code ?? 0, out: stdout + stderr, after, directory });
          } catch (problem) {
            reject(problem);
          }
        }),
      );
    });
  return { run, received, show };
}
