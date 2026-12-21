const LIMIT = 20;

/** Replace our list of collection depots with the supplier's. */
export async function refreshDepots({ supplier, store, log }) {
  const depots = [];
  for (let offset = 0; ; offset += LIMIT) {
    const { data } = await supplier.get('/v1/depots', { offset, limit: LIMIT });
    depots.push(...data.map(({ code, town }) => ({ code, town })));
    if (data.length < LIMIT) break;
  }

  store.state.depots = depots;
  await store.save();
  log(`depots: ${depots.length}`);
  return depots.length;
}
