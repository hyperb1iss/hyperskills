import { dayFrom, written } from './days.js';

const MONTH = 30 * 24 * 60 * 60 * 1000;

/** The first day the insurer takes a claim for rent that has been unpaid since `unpaid`. */
export function claimFrom({ insurance }, unpaid) {
  const since = dayFrom(unpaid);
  return { from: written(new Date(since.getTime() + insurance.waitMonths * MONTH)) };
}
