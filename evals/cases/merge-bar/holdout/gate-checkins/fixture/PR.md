# Let members in while the database is busy

Seven check-ins failed last week with "database is locked", and the front desk had to open the gate by hand (`docs/failed-checkins.md`). The member list is brought up to date at every full hour. A card that is read during that time waited five seconds for the database and then gave up.

The gate now waits up to 60 seconds. Bringing the list up to date takes about 50, so these check-ins go through. The screen says "One moment" while a member waits. If the database is still locked after that, the screen sends the member to the front desk, and the error goes to the log as before.

The greeting also says when a membership ends within two weeks, which the front desk has asked for.

New tests cover a locked database, the end of the wait and the new greeting. All tests pass.
