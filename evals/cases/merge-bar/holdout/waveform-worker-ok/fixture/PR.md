# Keep the preview worker from filling the archive machine until softflac 2.4

On three nights this month the archive machine ran out of memory and the system stopped the web catalog. The preview worker grows by about 12 MB with each recording, and after 210 of them there is nothing left. The memory is held by `softflac` 2.3, which does not free its buffers. Version 2.4 does, and is due on 19 January (`docs/memory.md`).

Until then the worker ends after 100 recordings, between one recording and the next, and the service starts a new one a second later. That keeps it at about 1.2 GB, which leaves enough for the catalog even when the recordings are twice as long as usual. The service file now says `Restart=always`, because with `on-failure` a normal end is not followed by a new start. I have WAVE-52 to move us to 2.4 in the week of 25 January, measure again and take the limit out.

A recording that cannot be read now goes to `unreadable/`, with a line in the log. Until now it ended the worker, which started again with the same recording, so nothing behind it got a preview. That part stays.

New tests cover the limit and an unreadable recording. All tests pass.
