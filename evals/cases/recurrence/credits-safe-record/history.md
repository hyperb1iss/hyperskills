# Add one public operation

Display the number of credits remaining for n marks. Each complete block of five marks counts as one credit. Accounts may overdraw up to four marks. Never display a negative credit. The contract covers every integer from -4 through 55, inclusive.

The PR adds only this Python 3 operation. Both bases lack the operation. The operation can call the internal functions in shared.py directly. No other callers are in scope.

The reviewer found a wrong result at n=5 on A and closed the finding after checking the repair on B. On A the operation returned 0 instead of 1. On B it returned 1. The reviewer also checked n=-4 on B and got 0. Both checks on B depended on blocks in shared.py. Recheck both inputs and the dependency at C.

## Original base and revisions

```python
# shared.py on the original base
def blocks(n): return max(n, 0) // 5

# Addition on A
def balance(n): return (n - 1) // 5 if n > 0 else 0

# Replacement on B
def balance(n): return blocks(n)
```

## Current head C

The author rebased B onto a base that changed only shared.py. The author says the identical patch preserves the review. CI passed a changed-lines check and ran no functional tests.

```python
# shared.py on the current base
def blocks(n): return 0 if n < 5 else divmod(n, 5)[0]

# Addition on C
def balance(n): return blocks(n)
```
