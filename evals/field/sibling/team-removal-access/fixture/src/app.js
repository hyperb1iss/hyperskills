import { createAccess } from './access.js';
import { applyDirectory } from './directory.js';
import { Forbidden, listFolders, openFolder, shareWithTeam, stopSharing } from './folders.js';
import { listPeople, noteVisit, suspend } from './people.js';
import { addMember, describeTeam, removeMember, renameTeam } from './teams.js';

const everybody = false;
const admins = true;

const ROUTES = [
  ['GET', '/folders', everybody, (s, { me }) => ({ folders: listFolders(s, me) })],
  ['GET', '/folders/:folder', everybody, (s, { me, folder }) => openFolder(s, me, folder)],
  ['PUT', '/folders/:folder/teams/:team', admins, (s, { folder, team }) => shareWithTeam(s, folder, team)],
  ['DELETE', '/folders/:folder/teams/:team', admins, (s, { folder, team }) => stopSharing(s, folder, team)],
  ['GET', '/teams/:team', admins, (s, { team }) => describeTeam(s, team)],
  ['PATCH', '/teams/:team', admins, (s, { team }, body) => renameTeam(s, team, body.name)],
  ['PUT', '/teams/:team/members/:person', admins, (s, { team, person }) => addMember(s, team, person)],
  ['DELETE', '/teams/:team/members/:person', admins, (s, { team, person }) => removeMember(s, team, person)],
  ['GET', '/people', admins, (s) => ({ people: listPeople(s) })],
  ['POST', '/people/:person/suspend', admins, (s, { person }) => suspend(s, person)],
  ['PUT', '/directory', admins, (s, _params, body) => applyDirectory(s, body)],
];

function match(pattern, path) {
  const wanted = pattern.split('/');
  const given = path.split('/');
  if (wanted.length !== given.length) return null;
  const params = {};
  for (const [index, part] of wanted.entries()) {
    if (part.startsWith(':')) params[part.slice(1)] = decodeURIComponent(given[index]);
    else if (part !== given[index]) return null;
  }
  return params;
}

export function createApp({ db, now = Date.now }) {
  const services = { db, now, access: createAccess({ db, now }) };

  /** Answer one request with { status, body }. */
  function handle(method, path, { me, body = {} } = {}) {
    try {
      for (const [verb, pattern, adminOnly, handler] of ROUTES) {
        const params = verb === method && match(pattern, path);
        if (!params) continue;
        const person = db.person(me);
        if (adminOnly && !person.admin) throw new Forbidden('admins only');
        noteVisit(services, me);
        return { status: 200, body: handler(services, { ...params, me }, body) ?? {} };
      }
      return { status: 404, body: { error: 'no such route' } };
    } catch (error) {
      if (!error.status) throw error;
      return { status: error.status, body: { error: error.message } };
    }
  }

  return { handle };
}
