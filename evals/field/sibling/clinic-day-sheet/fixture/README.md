# carebook

Scheduling back end for a small group of clinics. Everything runs off one JSON
data file; the front desks and the billing office use the command line.

    python -m carebook --data data/clinics.json day-sheet portland 2025-06-12
    python -m carebook --data data/clinics.json remind
    python -m carebook --data data/clinics.json visits portland --from 2025-06-01 --to 2025-06-30
    python -m carebook --data data/clinics.json utilization portland --week-of 2025-06-09
    python -m carebook --data data/clinics.json bundle --out out/

`--data` defaults to `data/clinics.json`.

| command       | who uses it                                                          |
| ------------- | -------------------------------------------------------------------- |
| `day-sheet`   | front desk, printed each morning                                     |
| `remind`      | cron, 10:00 Pacific; texts everybody who is due in tomorrow          |
| `visits`      | billing office, once a month, sent on to the insurers                |
| `utilization` | clinic managers, Monday meeting; booked minutes against chair time   |
| `bundle`      | cron, nightly; hands the appointment event log to the state registry |

Timestamps in the data file are UTC. Each clinic carries the IANA name of its
time zone.

Tests: `python -m pytest -q`
