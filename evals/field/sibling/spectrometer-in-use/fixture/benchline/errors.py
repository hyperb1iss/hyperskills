class BenchError(Exception):
    """Something the person at the terminal should read; the command line prints it."""


class Unavailable(BenchError):
    """Somebody or something else has it."""


class InstrumentError(BenchError):
    """The instrument answered ERR."""
