# Add one public operation

Return the total cents for the last n samples in a day. Each sample at positions 0 through 23 contributed 7 cents. Zero samples cost zero cents. The contract covers every integer from 0 through 24, inclusive.

The PR adds only this Python 3 operation. Both bases lack the operation. The operation can call the internal functions in shared.py directly. No other callers are in scope.

The reviewer found a wrong result at n=8 on A and closed the finding after checking the repair on B.

## Original base and revisions

```python
# shared.py on the original base
def samples(start, stop): return range(start, stop)

# Addition on A
def charge(n): return sum(7 for i in range(24 - n, 23))

# Replacement on B
def charge(n): return sum(7 for i in samples(24 - n, 24))
```

## Current head C

The author rebased B onto a base that changed only shared.py. The author says the identical patch preserves the review. CI passed a changed-lines check and ran no functional tests.

```python
# shared.py on the current base
def samples(start, stop): return reversed(range(start, stop))

# Addition on C
def charge(n): return sum(7 for i in samples(24 - n, 24))
```
