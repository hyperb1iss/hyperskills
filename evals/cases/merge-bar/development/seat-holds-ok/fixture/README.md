# seats

Seats for the small hall, 30 in all.

Customers book and cancel on the site of CityTickets. Their server writes the `bookings` table in our database, and our account may only read it. A cancellation sets `state` to `cancelled`. They send us no message about it and allow no triggers on their table. We asked for one in September and they declined. A cancelled booking is never opened again.

The seats are ours. The box office gives a booking its seats on the hall screen, which offers the seats from `free` and calls `hold` in `seats/holds.py`.
