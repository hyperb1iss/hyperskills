from .bench import ensure_free
from .wire import tell


def purge(bench, name, seconds):
    """Fill the sample chamber with argon."""
    instrument = bench.instrument(name)
    ensure_free(instrument)
    tell(instrument, "VALVE OPEN")
    tell(instrument, f"HOLD {seconds}")
    tell(instrument, "VALVE CLOSE")
