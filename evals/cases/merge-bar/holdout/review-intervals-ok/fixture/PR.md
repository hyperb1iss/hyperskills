# Bring hard cards back sooner than easy ones

A card marked `hard` waits just as long as one marked `right`, because both double the interval. With the new intervals a hard card waits 1.3 times as long as before and a right one 2.5 times (`docs/intervals.md`).

`RECALL_NEW_INTERVALS` sets the percentage of learners who get them, so that the teaching team can compare the two groups first. A learner who has them keeps them when the number goes up, and 0 takes everybody back to the current intervals from their next answer on. Nothing changes until it is set. I will set it to 5 on 11 January, and the team decides on 1 February. Each line in the log of answers now says which intervals the learner has. RCL-88 (mine, for the week after) removes the setting and whichever calculation we do not keep.

The cards for today now start with the one that has waited longest. They were in the order of the alphabet, so with more than 40 due every day a word like "øy" never came up. This goes to everybody at once, since it does not touch the intervals.

New tests cover the new intervals, the groups and the order. All tests pass.
