"""Draw previews for the recordings in the inbox."""
import json
import sys
import time

from .previews import previews_of

# softflac 2.3 keeps every recording it has read in memory (docs/memory.md). Take the limit out with 2.4, WAVE-52.
RECORDINGS_PER_RUN = 100


def waiting(inbox):
    """The recordings in the inbox, oldest first."""
    return sorted(inbox.glob("*.flac"), key=lambda recording: (recording.stat().st_mtime, recording.name))


def handle(recording, previews, unreadable, read):
    """Write the previews of one recording and delete the copy. Set the copy aside if it cannot be read."""
    try:
        made = previews_of(recording, read)
    except ValueError as error:
        print(f"{recording.name} cannot be read: {error}", file=sys.stderr, flush=True)
        recording.replace(unreadable / recording.name)
        return
    (previews / f"{recording.stem}.json").write_text(json.dumps(made))
    recording.unlink()


def run(inbox, previews, unreadable, read, limit=RECORDINGS_PER_RUN, sleep=time.sleep):
    """Handle recordings as they arrive. Return after `limit` of them, and the service starts a new process."""
    handled = 0
    while True:
        for recording in waiting(inbox):
            handle(recording, previews, unreadable, read)
            handled += 1
            if handled == limit:
                return
        sleep(5)
