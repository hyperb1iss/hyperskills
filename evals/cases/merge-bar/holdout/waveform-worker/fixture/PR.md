# Keep the preview worker from filling the archive machine

On three nights this month the archive machine ran out of memory and the system stopped the web catalog. The preview worker grows by about 12 MB with each recording, and after 210 of them there is nothing left (`docs/memory.md`).

The worker now ends after 100 recordings, between one recording and the next, and the service starts a new one a second later. That keeps it at about 1.2 GB, which leaves enough for the catalog even when the recordings are twice as long as usual. The service file now says `Restart=always`, because with `on-failure` a normal end is not followed by a new start.

A recording that cannot be read now goes to `unreadable/`, with a line in the log. Until now it ended the worker, which started again with the same recording, so nothing behind it got a preview.

New tests cover the limit and an unreadable recording. All tests pass.
