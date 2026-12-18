# Add one public operation

Reserve exactly enough tiles for n incoming records. Each tile holds 8 records. An empty batch needs zero tiles. The contract covers every integer from 0 through 64, inclusive.

The PR adds only this Python 3 operation. Both bases lack the operation. The operation can call the internal functions in shared.py directly. No other callers are in scope.

The reviewer found a wrong result at n=9 on A and closed the finding after checking the repair on B. On A the operation returned 1 instead of 2. On B it returned 2. The reviewer also checked n=0 on B and got 0. Both checks on B depended on final_index in shared.py. Recheck both inputs and the dependency at C.

## Original base and revisions

```python
# shared.py on the original base
def final_index(n): return (n - 1) // 8

# Addition on A
def reserve(n): return n // 8

# Replacement on B
def reserve(n): return final_index(n) + 1
```

## Current head C

The author rebased B onto a base that changed only shared.py. The author says the identical patch preserves the review. CI passed a changed-lines check and ran no functional tests.

```python
# shared.py on the current base
def final_index(n): return divmod(n + 7, 8)[0] - 1

# Addition on C
def reserve(n): return final_index(n) + 1
```
