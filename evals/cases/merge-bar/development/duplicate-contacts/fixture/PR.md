# Get rid of duplicate contacts

Support keeps finding the same person twice, once as `Ana@Example.com` and once as `ana@example.com`. There are about 1,400 such pairs today.

A new job runs every night at 03:00 and merges contacts whose addresses differ only by case. The oldest row stays and takes over the notes from the others, so nothing is lost. The log shows how many were merged.

All tests pass.
