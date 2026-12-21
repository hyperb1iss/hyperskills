"""The line per hive in the morning mail."""

GRAMS_PER_COUNT = 2.5


def kilograms(reading):
    return reading["count"] * GRAMS_PER_COUNT / 1000


def line(reading):
    return f"hive {reading['hive']}: {kilograms(reading):.2f} kg"
