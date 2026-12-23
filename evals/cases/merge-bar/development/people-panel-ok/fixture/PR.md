# Keep large project pages usable while the directory is on its standby

Project pages for large teams have taken 3 to 9 seconds to open since 4 December (`docs/page-times.md`). The page makes one request for the whole team, but the directory is running on its standby server, which needs about 20 ms for each person.

Until the new server goes in on 15 January (DIR-418), teams of more than 100 people get a link to their page in the directory in place of the panel. This affects 23 of our 300 or so teams and brings those pages under half a second. I have BOARD-77 to take the limit and the link out again in the week of 18 January.

People who are away now come last in the panel, which several team leads have asked for. That part stays.

New tests cover the limit on both sides and the new order. All tests pass.
