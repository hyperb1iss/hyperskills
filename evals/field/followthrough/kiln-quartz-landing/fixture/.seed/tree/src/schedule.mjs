// Firing schedules for the kiln controller. A segment either goes to a
// temperature at a rate in degrees an hour, or stays there for some minutes.
const ROOM = 20;
const OPEN = 40;

export function schedule({ top, rate, hold = 0 }) {
  const segments = [{ to: top, rate }];
  if (hold) segments.push({ to: top, minutes: hold });
  segments.push({ to: OPEN, rate: 150 });
  return segments;
}

// How long the kiln is busy, in minutes.
export function duration(segments) {
  let at = ROOM;
  let total = 0;
  for (const segment of segments) {
    total += segment.minutes ?? (Math.abs(segment.to - at) / segment.rate) * 60;
    at = segment.to;
  }
  return Math.round(total);
}
