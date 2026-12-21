export class Forbidden extends Error {
  status = 403;
}

export function listFolders({ db, access }, personId) {
  return [...access.foldersFor(personId)].map((id) => ({ id, name: db.folder(id).name }));
}

export function openFolder({ db, access }, personId, folderId) {
  const { id, name, parent } = db.folder(folderId);
  if (!access.canOpen(personId, id)) throw new Forbidden('you cannot open this folder');
  return { id, name, parent };
}

export function shareWithTeam({ db, access }, folderId, teamId) {
  const { teams } = db.folder(folderId);
  const { members } = db.team(teamId);
  if (teams.includes(teamId)) return;
  db.updateFolder(folderId, { teams: [...teams, teamId] });
  members.forEach(access.forget);
}

export function stopSharing({ db }, folderId, teamId) {
  const teams = new Set(db.folder(folderId).teams);
  if (teams.delete(teamId)) db.updateFolder(folderId, { teams: [...teams] });
}
