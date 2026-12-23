# meter

What a stay in the town's two car parks costs. A ticket machine runs `python -m meter CAR_PARK ARRIVAL DEPARTURE` and prints the answer on the ticket.

A stay is paid by the hour, and an hour that has started counts in full. Each hour costs what is asked at the moment it starts.

`data/rates.csv` holds the prices in pence. The parking office edits it here, and a change reaches the machines within the hour. Each line has a car park, a start, an end and a price. Where two lines cover the same moment, the one that starts later counts.

`data/events.csv` holds the prices during events. The parking office edits it here too. A price in this file counts before one in `data/rates.csv`.
