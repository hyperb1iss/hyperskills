# Give back the seats of cancelled bookings

When a booking is cancelled, its seats stay held. On Saturday the screen showed the hall as full with nine seats empty, and the door list still had the names of people who had cancelled.

CityTickets marks the booking as cancelled in their table and does not tell us, so there is no moment at which we could give the seats back. The seat plan, the door list and new holds now release the seats of cancelled bookings before they look at a show. That covers every place that reads the holds.

The door list is now in the order of the seats, so A2 comes before A10.

New tests cover all three places and the new order. All tests pass.
