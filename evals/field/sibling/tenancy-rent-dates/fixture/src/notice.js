import { Refused } from './book.js';
import { dayFrom, written } from './days.js';

const NOTICE = 2; // months

export async function giveNotice(book, id, { given }) {
  const tenancy = book.tenancy(id);
  if (tenancy.ended) throw new Refused(`the tenancy already ends on ${tenancy.ended}`);

  const from = dayFrom(given);
  const end = Date.UTC(from.getUTCFullYear(), from.getUTCMonth() + NOTICE, from.getUTCDate());
  tenancy.ended = written(new Date(end));
  await book.save();
  return { ends: tenancy.ended };
}
