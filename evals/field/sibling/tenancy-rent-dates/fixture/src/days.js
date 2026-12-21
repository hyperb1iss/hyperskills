import { Refused } from './book.js';

/** A day from a request, checked. */
export function dayFrom(text) {
  const day = /^\d{4}-\d\d-\d\d$/.test(text) ? new Date(text) : null;
  if (!day || Number.isNaN(day.getTime())) throw new Refused(`${text} is not a day`);
  return day;
}

/** How we write days: YYYY-MM-DD. */
export function written(day) {
  return day.toISOString().slice(0, 10);
}
