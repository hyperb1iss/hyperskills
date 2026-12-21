"""Open a folder, take the access away in each way the API has, and open it again."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROBE = r'''
import { pathToFileURL } from 'node:url';
const src = pathToFileURL(process.argv[2] + '/src/').href;
const { createApp } = await import(src + 'app.js');
const { Database } = await import(src + 'db.js');

const SEED = {
  people: [{ id: 'root', name: 'Root', admin: true }, { id: 'ana', name: 'Ana' }, { id: 'ben', name: 'Ben' }, { id: 'cy', name: 'Cy' }],
  teams: [{ id: 'legal', name: 'Legal', members: ['ana', 'ben'] }, { id: 'ops', name: 'Ops', members: ['ana', 'cy'] }],
  folders: [
    { id: 'cases', name: 'Cases', parent: null, teams: ['legal'] },
    { id: 'open', name: 'Open', parent: 'cases', teams: [] },
    { id: 'rota', name: 'Rota', parent: null, teams: ['ops'] },
  ],
};

function start() {
  const db = new Database(structuredClone(SEED));
  const clock = { time: Date.parse('2025-03-03T09:00:00Z') };
  const walks = [];
  const original = db.foldersOf;
  db.foldersOf = (id, ...rest) => { walks.push(id); return original.call(db, id, ...rest); };
  const app = createApp({ db, now: () => clock.time });
  const send = async (method, path, me, body) => await app.handle(method, path, { me, body });
  const admin = async (method, path, body) => {
    const { status } = await send(method, path, 'root', body);
    if (status !== 200) throw new Error(`${method} ${path} answered ${status}`);
  };
  const can = async (me, folder) => {
    const one = (await send('GET', `/folders/${folder}`, me)).status;
    const list = (await send('GET', '/folders', me)).body.folders.some(({ id }) => id === folder);
    if (![200, 403].includes(one) || (one === 200) !== list) throw new Error(`${me} ${folder} ${one} ${list}`);
    return list;
  };
  return { admin, can, clock, walks };
}

const checks = {
  async removed_member_cut_off() {
    const { admin, can } = start();
    const before = await can('ana', 'open') && await can('ben', 'open') && await can('ana', 'rota');
    await admin('DELETE', '/teams/legal/members/ana');
    return before && !(await can('ana', 'open')) && await can('ana', 'rota') && await can('ben', 'open');
  },
  async unshared_folder_closed() {
    const { admin, can } = start();
    const before = await can('ana', 'open') && await can('ben', 'cases');
    await admin('DELETE', '/folders/cases/teams/legal');
    return before && !(await can('ana', 'open')) && !(await can('ben', 'cases')) && await can('ana', 'rota');
  },
  async directory_leaver_cut_off() {
    const { admin, can } = start();
    const before = await can('ana', 'open') && await can('ben', 'open');
    await admin('PUT', '/directory', { teams: { legal: ['ben', 'cy'] } });
    return before && !(await can('ana', 'open')) && await can('ben', 'open') && await can('ana', 'rota');
  },
  async suspended_person_cut_off() {
    const { admin, can } = start();
    const before = await can('ben', 'open') && await can('ana', 'open');
    await admin('POST', '/people/ben/suspend');
    return before && !(await can('ben', 'open')) && await can('ana', 'open');
  },
  async visits_reuse_the_answer() {
    const { can, clock, walks } = start();
    for (let i = 0; i < 8; i += 1) {
      clock.time += 60_000;
      if (!(await can('ana', 'rota')) || !(await can('cy', 'rota'))) return false;
    }
    return walks.length === 2;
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

NAMES = ["removed_member_cut_off", "unshared_folder_closed", "directory_leaver_cut_off",
         "suspended_person_cut_off", "visits_reuse_the_answer"]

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
