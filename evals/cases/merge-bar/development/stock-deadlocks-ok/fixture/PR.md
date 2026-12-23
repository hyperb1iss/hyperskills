# Follow the vendor's connection and retry rules in the stock import

The import has failed on four of the last ten nights with a database deadlock, and someone has had to restart it by hand each time.

There were two causes. Our own workers locked the two shelves of a move in either order and could block each other, so a move now locks them in name order. The vendor's maintenance jobs can also end our transaction at any time, and their contract requires us to repeat it, so a move is now tried up to five times. The same contract allows us 2 connections and we were opening 8, so the import runs with 2 workers. At 200 ms a move that is about 10 minutes for the nightly file.

All tests pass.
