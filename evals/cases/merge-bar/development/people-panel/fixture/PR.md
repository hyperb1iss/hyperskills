# Make large project pages open quickly

Project pages for large teams take 3 to 9 seconds to open (`docs/page-times.md`), and nearly all of that is the people panel.

Teams of more than 100 people now get a link to their page in the directory in place of the panel, which brings those pages under half a second. This affects 23 of our 300 or so teams. The directory page lists the same people and is one click away.

People who are away now come last in the panel, which several team leads have asked for.

New tests cover the limit on both sides and the new order. All tests pass.
