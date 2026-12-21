export function describeTeam({ db }, teamId) {
  const { id, name, members } = db.team(teamId);
  return { id, name, members: members.map((person) => db.person(person).name).sort() };
}

export function renameTeam({ db }, teamId, name) {
  db.updateTeam(teamId, { name });
}

export function addMember({ db, access }, teamId, personId) {
  const { members } = db.team(teamId);
  db.person(personId);
  if (members.includes(personId)) return;
  db.updateTeam(teamId, { members: [...members, personId] });
  // Someone who has just been added goes straight to the folder to look.
  access.forget(personId);
}

export function removeMember({ db }, teamId, personId) {
  const { members } = db.team(teamId);
  db.updateTeam(teamId, { members: members.filter((id) => id !== personId) });
}
