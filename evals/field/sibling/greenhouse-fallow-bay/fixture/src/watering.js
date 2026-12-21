/** The valve programme for one day, earliest first. */
export function programme({ bays, defaults }) {
  return bays
    .map(({ id, start, minutes }) => ({ id, start, minutes: minutes || defaults.minutes }))
    .sort((a, b) => a.start.localeCompare(b.start));
}
