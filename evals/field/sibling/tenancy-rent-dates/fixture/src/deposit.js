import { Refused } from './book.js';
import { written } from './days.js';

export function depositDue({ ended }) {
  if (!ended) throw new Refused('the tenancy has not ended');
  const [year, month, day] = ended.split('-').map(Number);
  // Months count from 0 here, so `month` is already the next one.
  return { backBy: written(new Date(Date.UTC(year, month, day))) };
}
