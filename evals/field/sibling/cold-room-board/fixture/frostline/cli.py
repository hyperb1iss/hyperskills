import argparse

from .batteries import on_battery
from .board import board
from .defrost import icing
from .doors import openings
from .probes import drifted
from .reports import Site


def show_board(site):
    for room, now, low, high in board(site):
        yield f"{room.name}\t{now:.1f}\t{low:.1f} to {high:.1f}"


def show_defrost(site):
    for room, coil in icing(site):
        yield f"{room.name}\tcoil at {coil:.1f}"


def show_batteries(site):
    for room, hours in on_battery(site):
        yield f"{room.name}\t{room.logger}\t{hours:.0f} h left"


def show_probes(site):
    for room, degrees in drifted(site):
        yield f"{room.name}\t{room.logger}\toff by {degrees:+.1f}"


def show_doors(site):
    for room, count, due in openings(site):
        yield f"{room.name}\t{count}" + ("\thinges due" if due else "")


COMMANDS = {
    "board": show_board,
    "defrost": show_defrost,
    "batteries": show_batteries,
    "probes": show_probes,
    "doors": show_doors,
}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="frostline")
    parser.add_argument("--data", default="data")
    parser.add_argument("command", choices=COMMANDS)
    args = parser.parse_args(argv)
    for line in COMMANDS[args.command](Site.load(args.data)):
        print(line)
    return 0
