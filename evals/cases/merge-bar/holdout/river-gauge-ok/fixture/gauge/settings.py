"""The settings in gauge.ini. python -m gauge.settings FILE prints a file with today's names."""
import configparser
import logging
import sys
from dataclasses import dataclass

# Names that a setting had before, with today's name and how to get today's value.
OLD = {
    "minutes": ("seconds", lambda minutes: str(int(minutes) * 60)),
    "height_mm": ("height_cm", lambda mm: str(int(mm) / 10)),
}


@dataclass
class Settings:
    name: str
    seconds: int
    height_cm: float
    high_cm: float
    high_seconds: int


def parse(text):
    """The names and values in the text of gauge.ini."""
    file = configparser.ConfigParser(interpolation=None)
    file.read_string(text)
    return dict(file["gauge"])


def rename(values):
    """Give settings that have an old name today's name and value. If both names are there, today's counts."""
    renamed = {name: value for name, value in values.items() if name not in OLD}
    for old, (new, convert) in OLD.items():
        if old in values:
            logging.warning("gauge.ini: %s is now %s", old, new)
            renamed.setdefault(new, convert(values[old]))
    return renamed


def read(text):
    """Read the settings from the text of gauge.ini. Without the high water settings the pace never changes."""
    values = rename(parse(text))
    seconds = int(values["seconds"])
    return Settings(
        values["name"],
        seconds,
        float(values["height_cm"]),
        float(values.get("high_cm", "inf")),
        int(values.get("high_seconds", seconds)),
    )


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as file:
        print("[gauge]", *(f"{name} = {value}" for name, value in rename(parse(file.read())).items()), sep="\n")
