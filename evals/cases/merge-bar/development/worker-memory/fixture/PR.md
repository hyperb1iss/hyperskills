# Stop the mail worker from running out of memory

The worker's memory grows all day, and the machine has killed it twice this week, each time in the middle of a mail.

A worker now stops cleanly after 20,000 mails and the supervisor starts a fresh one, so memory stays under about 600 MB. No mail is lost, because the worker only stops between jobs. I ran it for a full day in staging and memory never went above that.

All tests pass.
