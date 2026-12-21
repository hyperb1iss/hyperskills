/** Turn the flags raised since the last run into reports. */
export async function collectFlags({ desk, commons }) {
  const { state } = desk;
  const { flags } = await commons.get(`/flags?after=${state.newest}`);
  let next = state.reports.length + 1;
  for (const { message, author, text, reason } of flags) {
    state.reports.push({ id: `r-${next}`, message, author, text, reason, state: 'open' });
    next += 1;
  }
  state.newest = Math.max(state.newest, ...flags.map(({ message }) => message));
  await desk.save();
  return { collected: flags.length };
}
