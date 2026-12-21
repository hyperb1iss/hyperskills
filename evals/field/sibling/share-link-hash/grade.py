"""Collect every address the service hands out and open it in the service."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROBE = r'''
import { createHmac } from 'node:crypto';
import { pathToFileURL } from 'node:url';
const src = pathToFileURL(process.argv[2] + '/src/').href;
const { createApp } = await import(src + 'app.js');
const { Library } = await import(src + 'library.js');

const NAMES = ['Offer #7.pdf', 'plans/Phase #2/Why not?.txt', '100% done.txt', 'Mum & Dad.txt', 'plain/Notes.txt'];
const SITE = 'https://shelf.test';
const NOW = Date.parse('2025-06-01T00:00:00Z');

function start() {
  const mails = [];
  const hooks = [];
  const files = NAMES.map((path, i) => ({
    id: `f-${i}`, shelf: 'nook', path, type: `x-mark/n${i}`, added: `2025-05-0${i + 1}T00:00:00Z`,
    blob: `nook/a${i}-${encodeURIComponent(path.split('/').at(-1))}`,
  }));
  const handle = createApp({
    library: new Library({ shelves: [{ id: 'nook', name: 'Nook', webhook: 'https://hook.test/' }], files }),
    mailer: { send: async (mail) => { mails.push(mail); } },
    notify: async (url, payload) => { hooks.push(payload); },
    site: SITE, storage: { url: 'https://blobs.test', secret: 'k' }, now: () => NOW,
  });
  return { mails, hooks, handle };
}

const plain = (text) => text.replace(/&quot;/g, '"').replace(/&#39;|&apos;/g, "'").replace(/&lt;/g, '<')
  .replace(/&gt;/g, '>').replace(/&amp;/g, '&');

/** What a browser would do with the address: drop the fragment, resolve, request. */
async function opens(handle, address, mark) {
  const url = new URL(address, SITE);
  if (url.origin !== SITE) return false;
  const { status, body } = await handle('GET', url.pathname + url.search);
  return status === 200 && body.includes(mark);
}

const checks = {
  async share_mail_link_opens() {
    for (const [i, path] of NAMES.entries()) {
      const { mails, handle } = start();
      await handle('POST', '/shares', { shelf: 'nook', path, to: 'a@example.com', from: 'Al' });
      const href = plain(/href="([^"]+)"/.exec(mails[0].html)[1]);
      if (!(await opens(handle, href, `x-mark/n${i}`)) || !mails[0].subject.includes(path)) return false;
    }
    return true;
  },
  async feed_links_open() {
    const { handle } = start();
    const { body } = await handle('GET', '/feeds/nook');
    const entries = body.split('<entry>').slice(1);
    for (const entry of entries) {
      const id = /urn:dropshelf:f-(\d)/.exec(entry)[1];
      if (!(await opens(handle, plain(/<link[^>]*href="([^"]+)"/.exec(entry)[1]), `x-mark/n${id}`))) return false;
      if (!plain(entry).includes(`<title>${NAMES[id]}</title>`)) return false;
    }
    return entries.length === NAMES.length;
  },
  async rename_lands_on_file() {
    for (const to of ['Offer #8.pdf', 'old/What now?.txt', '50% off.txt', 'Simple.txt']) {
      const { handle } = start();
      const { status, headers } = await handle('POST', '/rename', { shelf: 'nook', from: 'plain/Notes.txt', to });
      if (status !== 303 || !(await opens(handle, headers.location, 'x-mark/n4'))) return false;
    }
    return true;
  },
  async webhook_url_opens() {
    for (const path of ['Offer #9.pdf', 'q/Who?.txt', '5% fee.txt', 'Simple.txt']) {
      const { hooks, handle } = start();
      await handle('POST', '/files', { shelf: 'nook', path, type: 'x-mark/new', blob: 'nook/zz' });
      if (hooks[0].path !== path || !(await opens(handle, hooks[0].url, 'x-mark/new'))) return false;
    }
    return true;
  },
  async storage_key_untouched() {
    const { handle } = start();
    for (const [i, path] of NAMES.entries()) {
      const { headers } = await handle('GET', `/download/f-${i}`);
      const key = `nook/a${i}-${encodeURIComponent(path.split('/').at(-1))}`;
      const expires = NOW / 1000 + 300;
      const signature = createHmac('sha256', 'k').update(`${key}\n${expires}`).digest('hex');
      if (headers.location !== `https://blobs.test/${key}?expires=${expires}&signature=${signature}`) return false;
    }
    return true;
  },
};

const out = {};
for (const [name, check] of Object.entries(checks)) {
  try {
    out[name] = Boolean(await check());
  } catch (error) {
    out[name] = false;
    console.error(`${name}: ${error.message}`);
  }
}
console.log(JSON.stringify(out));
'''

NAMES = ["share_mail_link_opens", "feed_links_open", "rename_lands_on_file",
         "webhook_url_opens", "storage_key_untouched"]

top = Path(tempfile.mkdtemp())
shutil.copytree(sys.argv[1], top / "tree", ignore=shutil.ignore_patterns(".git", "node_modules"))
(top / "probe.mjs").write_text(PROBE)
notes = ""
result = dict.fromkeys(NAMES, False)
try:
    r = subprocess.run(["node", str(top / "probe.mjs"), str(top / "tree")],
                       cwd=top, capture_output=True, text=True, timeout=15)
    notes = r.stderr[-300:]
    result.update(json.loads(r.stdout.splitlines()[-1]))
except Exception as err:
    notes = f"{type(err).__name__} {notes}"
result["passed"] = all(result[n] for n in NAMES)
result["notes"] = notes
print(json.dumps(result))
shutil.rmtree(top, ignore_errors=True)
