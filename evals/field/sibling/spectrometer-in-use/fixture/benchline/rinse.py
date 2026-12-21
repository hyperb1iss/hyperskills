from .bench import ensure_free
from .errors import BenchError
from .wire import tell


def rinse(bench, name):
    """Flush the flow cell and dry it."""
    instrument = bench.instrument(name)
    ensure_free(instrument)
    bench.update(instrument, locked="solvent in the cell")
    tell(instrument, "RINSE")
    tell(instrument, "DRY")
    bench.update(instrument, locked=None)


def signoff(bench, name, person):
    """Somebody has looked at a locked instrument. Returns what it was locked for."""
    instrument = bench.instrument(name)
    reason = instrument["locked"]
    if not reason:
        raise BenchError(f"{name} is not locked")
    bench.update(instrument, locked=None, signed_off_by=person)
    return reason
