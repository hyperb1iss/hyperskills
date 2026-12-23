# meter

What a stay in the town's two car parks costs. A ticket machine runs `python -m meter CAR_PARK ARRIVAL DEPARTURE` and prints the answer on the ticket.

A stay is paid by the hour, and an hour that has started counts in full. Each hour costs what is asked at the moment it starts.

`data/rates.csv` holds the prices in pence. It comes from the county, which keeps one list for all its towns. The county's file replaces ours every night, so a line that we add is gone the next day. Each line has a car park, a first day, a last day and a price. Where two lines cover the same day, the one that starts later counts. The town decides about its own events, but the county's system has no prices for a part of a day.

`data/events.csv` holds the prices during events, which can start and end at any hour. The parking office edits it here. A price in this file counts before one in `data/rates.csv`.
