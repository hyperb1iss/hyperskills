# Restart the mail worker before the renderer's leak kills it

The worker's memory grows all day, and the machine has killed it twice this week, each time in the middle of a mail. The growth is a leak inside the vendor's compiled renderer, which they have confirmed (case 5512). Their advice for 4.x is to restart the process every 20,000 mails.

A worker now stops cleanly after 20,000 mails and the supervisor starts a fresh one. MAIL-77 covers the move to 4.2, which fixes the leak, and takes this limit out again. No mail is lost, because the worker only stops between jobs.

All tests pass.
