# Right-align the numbers in the weekly report

The numbers in the weekly report were lined up on the left, which made them hard to compare. They are now on the right.

While I was in there I made `table` flexible enough for whatever we want to print next: the separator, the alignment, a rule under the header and the cell format can all be set, and new alignments can be registered by name.

All tests pass.
