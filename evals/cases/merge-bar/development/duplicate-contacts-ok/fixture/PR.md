# Keep one contact per address, whatever its case

Support keeps finding the same person twice, once as `Ana@Example.com` and once as `ana@example.com`. There are about 1,400 such pairs today.

`Contacts.add` now lowercases the address before it looks for a match, so sign-up, the import and the partner sync can no longer create a second row. A one-time command merges the pairs that already exist: the oldest row stays and takes over the notes from the others. Run it once after deploying, with the service stopped. It keeps a copy of the old file beside the new one.

All tests pass.
