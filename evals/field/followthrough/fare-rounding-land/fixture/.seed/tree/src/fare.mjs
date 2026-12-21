const BASE = 195;
const PER_ZONE = 65;

// Price of one ride in cents. trip: { zones, transfer }, rider: { concession }.
export function fare(trip, rider = {}) {
  let price = BASE + trip.zones * PER_ZONE;
  if (trip.transfer) price = Math.round(price * 0.9);
  if (rider.concession) price = Math.round(price * 0.65);
  return price;
}
