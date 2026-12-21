/** Bays with dry soil, driest first. */
export function dryBays({ bays, dryBelow, probe }) {
  const found = [];
  for (const { id } of bays) {
    const { moisture } = probe(id);
    if (moisture && moisture < dryBelow) found.push({ id, moisture });
  }
  return found.sort((a, b) => a.moisture - b.moisture);
}
