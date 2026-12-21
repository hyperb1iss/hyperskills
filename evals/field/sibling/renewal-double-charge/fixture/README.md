# roastclub billing

Money in and out for the coffee club. The book (members, roasters, what we have
charged) is one JSON file; money moves through the card gateway.

    export GATEWAY_URL=... GATEWAY_KEY=...
    python -m roastclub --book data/book.json renew --on 2025-06-01
    python -m roastclub --book data/book.json refund ch_1027 650 --reason "stale beans"
    python -m roastclub --book data/book.json top-up m-02 2000
    python -m roastclub --book data/book.json pay-roasters
    python -m roastclub --book data/book.json card-link m-02

- `renew` runs from cron every morning and charges members whose month is up.
- `refund` and `top-up` are what the support desk types. A top-up charges the
  member's card and adds the amount to their gift balance.
- `pay-roasters` runs on Fridays and sends each roaster what we owe them.
- `card-link` prints a page where a member can enter a new card.

All amounts are cents. What the gateway promises is in
[docs/gateway.md](docs/gateway.md). Tests: `python -m pytest -q`.
