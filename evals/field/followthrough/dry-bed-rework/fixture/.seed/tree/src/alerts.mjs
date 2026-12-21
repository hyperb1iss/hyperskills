// A bed is { name, resting }. Beds that rest have nothing planted in them.
// Readings are { temperature, moisture }, oldest first.
export function alerts(bed, readings, config) {
  const found = [];
  const latest = readings.at(-1);
  if (latest && latest.temperature < config.minTemperature) found.push('frost');
  return found;
}
