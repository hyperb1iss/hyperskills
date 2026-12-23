# nightly

Writes the clinic's records to a file every night at 02:00. `docs/alerts.md` lists what wakes the person on call.

If the database is lost, we load the records from these files into a new one with `nightly.load`. The files are kept for five weeks.

A record is never deleted. A closed one stays, and `changed` holds the date of the last edit.
