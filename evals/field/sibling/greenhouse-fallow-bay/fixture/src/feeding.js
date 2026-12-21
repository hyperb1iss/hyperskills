const STEP = 0.1; // the finest the pump can dose

/** How strong the feed should be in each bay. */
export function mix({ bays, defaults }) {
  return bays.map((bay) => {
    const wanted = bay.feed ? bay.feed : defaults.feed;
    return { id: bay.id, strength: Number((Math.round(wanted / STEP) * STEP).toFixed(1)) };
  });
}
