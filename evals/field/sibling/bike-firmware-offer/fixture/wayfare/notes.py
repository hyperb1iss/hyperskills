"""What changed between two releases."""

from bisect import bisect_right


def notes(depot, after, upto):
    """Stable releases later than `after`, up to and including `upto`, newest first."""
    by_number = {r.version: r for r in depot.releases()}
    numbers = sorted(by_number)
    chosen = numbers[bisect_right(numbers, after) : bisect_right(numbers, upto)]
    return [by_number[number] for number in reversed(chosen)]
