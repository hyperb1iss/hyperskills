import { fare } from './fare.mjs';

// Groups of ten and up ride at fifteen percent off.
export function groupFare(trip, riders) {
  if (riders.length < 10) return riders.reduce((sum, rider) => sum + fare(trip, rider), 0);
  return riders.reduce((sum, rider) => sum + Math.round(fare(trip, rider) * 0.85), 0);
}
