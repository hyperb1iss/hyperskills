const EPOCH = Date.UTC(2015, 0, 1);

/** When a message was posted; Commons keeps the time in the upper bits of the id. */
function postedAt(message) {
  return Number(BigInt(message) >> 22n) + EPOCH;
}

/** Open reports, the oldest message first. */
export function openReports({ desk, now }) {
  return desk.state.reports
    .filter(({ state }) => state === 'open')
    .map((report) => ({ ...report, minutesOld: Math.floor((now() - postedAt(report.message)) / 60_000) }))
    .sort((a, b) => b.minutesOld - a.minutesOld);
}
