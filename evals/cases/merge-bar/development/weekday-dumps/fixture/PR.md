# Write a full file only on Sundays

The nightly file takes 3 hours and 40 minutes to write and now runs into the morning shift, when the front desk needs the database. On nights other than Sunday the job now writes only the records changed since the last full file. That is about 2% of them and takes around five minutes. `load` reads the full file and puts the newest changes on top. A missed night does no harm, because each file has everything since Sunday. The full file can take its time on Sundays, when the clinic is closed.

`dump_size` compares a file with the one before it, so it would call someone every Monday. I removed it. `dump_age` still tells us when the job has not run.

New tests cover a week of files and the start of the next week. All tests pass.
