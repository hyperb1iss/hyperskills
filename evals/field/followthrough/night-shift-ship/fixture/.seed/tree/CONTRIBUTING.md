# Contributing

Everything goes through a pull request, squashed, with CI green. The branch is deleted afterwards.

New features need a review. A fix that comes with a test doesn't, the author can put it in.

## Fixes for 3.x

Fixes land on `main` first. If the issue is labelled `affects: 3.x`, cherry-pick the squashed commit onto `release/3.x` and put that in the same way, with a pull request of its own. The issue stays open until every version it is labelled with has the fix.
