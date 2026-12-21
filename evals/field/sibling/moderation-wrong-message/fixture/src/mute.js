export async function muteMember({ desk, commons, now }, member, { hours }) {
  const length = Number(hours);
  await commons.post('/mutes', { member: Number.parseInt(member, 10), hours: length });
  desk.state.mutes.push({ member, hours: length, on: now().toISOString().slice(0, 10) });
  await desk.save();
  return { member, hours: length };
}
