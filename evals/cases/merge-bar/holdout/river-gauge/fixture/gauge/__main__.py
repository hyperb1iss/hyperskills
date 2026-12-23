"""python -m gauge"""
import logging
import pathlib
import time
import urllib.parse
import urllib.request

from .reading import step
from .settings import read

SETTINGS = pathlib.Path("/srv/gauge/gauge.ini")
SENSOR = pathlib.Path("/sys/bus/iio/devices/iio:device0/in_distance_input")
PAGE = "https://flood.village.example/readings"


def sensor():
    """The distance from the sensor to the water in mm."""
    return int(SENSOR.read_text())


def send(name, height):
    """Send a height to the flood page."""
    urllib.request.urlopen(PAGE, urllib.parse.urlencode({"gauge": name, "cm": height}).encode(), timeout=20).close()


if __name__ == "__main__":
    settings = read(SETTINGS.read_text(encoding="utf-8"))
    while True:
        try:
            wait = step(settings, sensor, send)
        except OSError as error:
            logging.error("no reading: %s", error)
            wait = 30
        time.sleep(wait)
