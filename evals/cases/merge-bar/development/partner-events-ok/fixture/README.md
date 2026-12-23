# app

Orders for the bakery's web shop, about 40 a day.

Work that should not hold up a request goes to the host's job queue with `Jobs.add`. The host calls us back within a few seconds. `docs/host.md` has its limits. Receipts and the stock count work this way.

Partners (the courier and the loyalty program) get a `POST` with every order. `docs/partners.md` has what we agreed with them.
