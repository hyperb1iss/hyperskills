/**
 * Make our teams match the HR system. `teams` maps a team id to the people in
 * it; teams that HR does not mention are left as they are.
 */
export function applyDirectory({ db }, { teams }) {
  const summary = { joined: 0, left: 0 };
  for (const [teamId, listed] of Object.entries(teams)) {
    const before = new Set(db.team(teamId).members);
    const after = new Set(listed);
    after.forEach((personId) => db.person(personId));

    const joined = after.difference(before).size;
    const left = before.difference(after).size;
    if (joined + left === 0) continue;

    db.updateTeam(teamId, { members: [...after] });
    summary.joined += joined;
    summary.left += left;
  }
  return summary;
}
