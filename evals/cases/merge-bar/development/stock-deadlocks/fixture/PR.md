# Fix deadlocks in the nightly stock import

The import has failed on four of the last ten nights with a database deadlock, and someone has had to restart it by hand each time.

The import now runs with 2 workers instead of 8, which makes a deadlock much less likely, and a move that still hits one is tried again up to five times with a growing pause. The new test applies 40 moves in opposite directions between two shelves and passes every time.

All tests pass.
