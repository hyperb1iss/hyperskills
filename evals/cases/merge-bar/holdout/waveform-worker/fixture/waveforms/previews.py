"""The previews of a recording: the loudest sample in each column."""

COLUMNS = {"small": 120, "large": 900}
_samples = {}


def samples_of(recording, read):
    """The samples of a recording, read once for all sizes."""
    if recording not in _samples:
        _samples[recording] = read(recording)
    return _samples[recording]


def peaks(samples, columns):
    """The loudest sample in each of `columns` equal parts."""
    edges = [len(samples) * column // columns for column in range(columns + 1)]
    return [max(map(abs, samples[start:end]), default=0) for start, end in zip(edges, edges[1:])]


def previews_of(recording, read):
    """Return {size: peaks} for all sizes."""
    return {size: peaks(samples_of(recording, read), columns) for size, columns in COLUMNS.items()}
