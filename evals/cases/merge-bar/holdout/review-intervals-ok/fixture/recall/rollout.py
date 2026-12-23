"""Give a change to some of the learners first."""
import zlib


def included(learner, percent):
    """Whether a learner is among the first `percent`. Whoever is in stays in when the number goes up."""
    return zlib.crc32(learner.encode()) % 100 < percent
