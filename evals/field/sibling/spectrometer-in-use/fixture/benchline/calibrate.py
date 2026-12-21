from .bench import ensure_free
from .wire import tell

REFERENCES = {1: 0.25, 2: 0.5, 3: 1.0}


def calibrate(bench, name):
    """Compare the reference filters with what they should read; returns the new factor."""
    instrument = bench.instrument(name)
    ensure_free(instrument)
    bench.update(instrument, mode="calibrating")
    ratios = []
    for number, expected in REFERENCES.items():
        tell(instrument, f"FILTER {number}")
        ratios.append(expected / float(tell(instrument, "READ")))
    factor = round(sum(ratios) / len(ratios), 4)
    bench.update(instrument, mode="ready", factor=factor)
    return factor
