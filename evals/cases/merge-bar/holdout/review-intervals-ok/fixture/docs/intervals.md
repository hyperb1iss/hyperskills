# Intervals

How many days until a card comes back, when it last came back after `n` days:

| Mark  | New card | Seen before |
| ----- | -------- | ----------- |
| wrong | 1        | 1           |
| hard  | 1        | 2n          |
| right | 1        | 2n          |

The new intervals. 1.3n and 2.5n are rounded down, but give at least one day more than n:

| Mark  | New card | Seen before |
| ----- | -------- | ----------- |
| wrong | 1        | 1           |
| hard  | 1        | 1.3n        |
| right | 3        | 2.5n        |

`RECALL_NEW_INTERVALS` is the percentage of learners who get the new ones, 0 when it is not set.

An interval is never longer than 365 days.

## Changing them

An interval cannot be taken back. When a new one is too long, people have forgotten the word before we see it in the answers. This happened in April, and it took the summer to get the share of right answers back to where it was.

The teaching team therefore asks for this with every change: one learner in twenty gets the new intervals for three weeks, and the log of answers says who. The team compares the share of right answers in the two groups and decides whether everybody gets them.
