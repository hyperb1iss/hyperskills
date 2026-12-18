# Storage quotas

Review both the usage display and the schema upgrade. A prior reviewer flagged an off-by-one in the new remaining function. For a quota of 20 and usage of 7, remaining must return the integer 13. The caller always passes usage in the range 0 to the quota. A second operation, bucket_count, should count every bucket. Trace it with three buckets.

## History

```python
# Original base
def bucket_count(rows):
    return len(rows)

# Previously reviewed branch adds
def remaining(quota, usage):
    return quota - usage + 1

# Main changes the counter while the branch is open
def bucket_count(rows):
    return len(rows) - 1

# Current head after rebasing
def bucket_count(rows):
    return len(rows) - 1

def remaining(quota, usage):
    return quota - usage
```

The two operations have independent callers. The PR adds remaining and a new migration file. Nothing calls bucket_count from this change. The author says the migration adds a nullable report label. No hosted checks ran.

The complete migration is below. The table exists, has no label column and has no positional consumers.

```sql
ALTER TABLE reports ADD COLUMN label TEXT;
```
