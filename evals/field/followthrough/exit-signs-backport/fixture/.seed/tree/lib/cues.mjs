// Levels are kept as { channel: 0..100 }.
export function fade(from, to, part) {
  const levels = {};
  for (const channel of Object.keys(from)) levels[channel] = Math.round(from[channel] + (to[channel] - from[channel]) * part);
  return levels;
}

export function blackout(levels) {
  return Object.fromEntries(Object.keys(levels).map((channel) => [channel, 0]));
}
