# nightly

Writes the clinic's records to a file every night at 02:00. `docs/alerts.md` lists what wakes the person on call.

The files are for the statistics office, which loads them with `nightly.load` each morning for its reports. We do not restore from them: `docs/recovery.md` says how we get the database back.

A record is never deleted. A closed one stays, and `changed` holds the date of the last edit.
