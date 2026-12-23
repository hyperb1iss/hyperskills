# waveforms

Draws the waveform previews for the radio archive: a small one for search results and a large one for the page of a recording.

The archive keeps the original of each recording and puts a copy into `inbox/`. The copy gets its final name once it is complete. Every recording has its own number and is copied once. The worker writes the previews to `previews/` and deletes the copy. A copy it cannot read goes to `unreadable/`, with a line in the log. There is one worker (`deploy/waveforms.service`). A release installs the package and the service file and restarts the worker.

The worker ends after 100 recordings and the service starts a new one (`docs/memory.md`).

Recordings are read with `softflac` 2.3. It returns the samples as an array of 16-bit numbers, 8,000 for each second, and raises `ValueError` for a file it cannot read. A recording is 12 minutes long on average, which makes about 12 MB of samples, and takes four seconds.

The worker shares its machine with the web catalog.
