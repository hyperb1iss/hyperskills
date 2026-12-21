import { written } from './days.js';

const HALF_YEAR = 6;

/** Boiler visits due in a month such as "2025-11", earliest first. */
export function inspections({ properties }, month) {
  return properties
    .map(({ id, address, boilerSeen }) => ({ property: id, address, due: nextVisit(boilerSeen) }))
    .filter(({ due }) => due.startsWith(month))
    .sort((a, b) => a.due.localeCompare(b.due));
}

function nextVisit(last) {
  const visit = new Date(last);
  const months = visit.getUTCFullYear() * 12 + visit.getUTCMonth() + HALF_YEAR;
  visit.setUTCFullYear(Math.floor(months / 12), months % 12);
  return written(visit);
}
