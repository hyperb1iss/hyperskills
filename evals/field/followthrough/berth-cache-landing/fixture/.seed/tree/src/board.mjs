// The departure board. `harbour.berthFor(sailing, tide)` asks the harbour
// service, which takes about a tenth of a second per call.
export class Board {
  constructor(harbour) {
    this.harbour = harbour;
    this.sailings = [];
  }

  // Runs every morning at 04:30 with the sailings for the day.
  startDay(sailings) {
    this.sailings = sailings;
  }

  rows(tide) {
    return this.sailings.map((sailing) => ({
      time: sailing.time,
      route: sailing.route,
      berth: this.harbour.berthFor(sailing, tide),
    }));
  }
}
