# Contributing

CI runs the tests and replays `samples/`. When a change moves the numbers, `python3 tools/replay.py` writes the new ones.

## Review

`hive/wire.py` is what the scales out in the field speak, and nobody can update those, so a change there waits for @petraso. Everything else goes in without a review: the author squashes it once CI is green. A draft is something that is not finished.

## Descriptions

The descriptions of what went in are sent to the beekeepers every month. If the work turned out differently from what you wrote at the start, bring the description up to date.

## Reports from the field

An issue from a beekeeper stays open until the fix is on main. Then tell them there what they will notice, and close it. It is the only mail they get from us.
