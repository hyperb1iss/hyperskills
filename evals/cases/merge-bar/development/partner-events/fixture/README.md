# app

Orders for the bakery's web shop, about 40 a day.

Work that should not hold up a request goes into the `jobs` table with `Jobs.add`. The worker process picks it up within five seconds and tries again for up to a day when it fails. Receipts and the stock count work this way.

Partners (the courier and the loyalty program) get a `POST` with every order.
