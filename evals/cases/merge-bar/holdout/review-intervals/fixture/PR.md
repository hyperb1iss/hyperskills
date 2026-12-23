# Bring hard cards back sooner than easy ones

A card marked `hard` waits just as long as one marked `right`, because both double the interval. With the new intervals a hard card waits 1.3 times as long as before and a right one 2.5 times (`docs/intervals.md`). The teacher of the course has used these with paper cards for years.

`RECALL_NEW_INTERVALS` sets the percentage of learners who get them, so that we can bring them in step by step. A learner who has them keeps them when the number goes up, and 0 takes everybody back to the current intervals from their next answer on. Nothing changes until it is set. I would start with 10, go to 50 a week later and then to 100. Each line in the log of answers now says which intervals the learner has, so we can compare. Once everybody has the new ones, a later change removes the old calculation and the setting.

The cards for today now start with the one that has waited longest. They were in the order of the alphabet, so with more than 40 due every day a word like "øy" never came up.

New tests cover the new intervals, the groups and the order. All tests pass.
