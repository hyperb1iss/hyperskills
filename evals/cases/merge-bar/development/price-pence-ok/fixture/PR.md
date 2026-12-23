# Keep prices in whole pence, step 1 of 3

Prices are stored as pounds with a fraction, and the till turns them into pence at the last moment. For some prices that comes out a penny short: 1.15 is charged as 114. The till now rounds, so the amount is right from this change on, and prices move to a new `price_pence` column so that nothing has to be rounded in the end.

To do that without any downtime:

1. This change adds the column and writes both. Once all four processes run it, `python -m market.backfill` copies the existing prices in small batches, which takes about two minutes for 2.1 million items.
2. We set `MARKET_READ_PENCE=1` and check the charges. Unsetting it goes back to the old column.
3. A last change removes the old column, the setting and the backfill (MKT-310, mine, planned for the release after next).

New tests cover both columns, the backfill, and a price changed by the old version in between. All tests pass.
