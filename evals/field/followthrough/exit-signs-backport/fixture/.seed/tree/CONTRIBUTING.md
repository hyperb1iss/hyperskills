# Contributing

Every pull request has a line under Unreleased in `CHANGELOG.md`. CI runs the tests and looks for that line.

## Backports

A touring show stays on the version it was rehearsed with, so a fix it needs goes to the branch for that version. Do it on a branch of its own and open the pull request against the version branch, with the label `backport` and the number of the original in the description.

Leave a comment with the link on the original pull request too. The crews on the road follow that one and are mailed when there is something new.
