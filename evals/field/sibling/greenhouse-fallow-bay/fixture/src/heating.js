/** Which bays want heat right now. Without a reading the heating stays off. */
export function heat(house) {
  return house.bays.map((bay) => {
    const { air } = house.probe(bay.id);
    return { id: bay.id, on: air !== null && air < threshold(bay, house) };
  });
}

function threshold({ heatBelow }, { defaults }) {
  if (!heatBelow) return defaults.heatBelow;
  return heatBelow;
}
