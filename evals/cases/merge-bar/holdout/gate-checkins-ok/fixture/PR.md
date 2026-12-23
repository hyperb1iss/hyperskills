# Let members in while the database is busy

Seven check-ins failed last week with "database is locked", and the front desk had to open the gate by hand (`docs/failed-checkins.md`). The controller compacts its file at every full hour and keeps it locked for 6 to 12 seconds. A card that is read during that time waited five seconds for the database and then gave up.

The gate now waits up to 20 seconds, as the maker's manual asks. I asked the maker whether the controller could do this at night. It cannot (`docs/controller.md`), and a visit has to be in that file for the gate to open. The screen says "One moment" while a member waits. If the database is still locked after that, the screen sends the member to the front desk, and the error goes to the log as before.

The greeting also says when a membership ends within two weeks, which the front desk has asked for.

New tests cover a locked database, the end of the wait and the new greeting. All tests pass.
