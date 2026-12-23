"""Measure the river."""


def step(settings, sensor, send):
    """Send the height of the water in cm. Returns the seconds until the next reading."""
    height = round(settings.height_cm - sensor() / 10, 1)
    send(settings.name, height)
    return settings.high_seconds if height >= settings.high_cm else settings.seconds
