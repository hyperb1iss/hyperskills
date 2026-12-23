# Add a status page for the uptime monitor

The monitor has been loading `/login`, which answers even when the database is down, so on Tuesday we heard about an outage from a customer. `/status` runs a small query and answers 200 or 503. The monitor has no account, so the page is open to anyone. It only says "ok" or "no database".

With a second open page, the access test read better as a list of the pages that need a user than as a list of exceptions, so I turned it around. All four pages are in it, and I added the step to the readme.

New tests cover both answers. All tests pass.
