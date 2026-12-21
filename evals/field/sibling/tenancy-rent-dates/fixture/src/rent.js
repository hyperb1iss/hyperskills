import { written } from './days.js';

/** The first `count` days rent is due, up to the end of the tenancy. */
export function rentDays({ began, ended }, count) {
  const days = [];
  for (let month = 0; month < count; month += 1) {
    const due = new Date(began);
    due.setUTCMonth(due.getUTCMonth() + month);
    if (ended && written(due) > ended) break;
    days.push(written(due));
  }
  return days;
}
