import argparse
import sys

from .depot import Depot, UnknownUnit
from .notes import notes
from .offer import offer
from .outdated import outdated
from .prune import prune
from .signing import unsigned


def build_parser():
    parser = argparse.ArgumentParser(prog="wayfare")
    parser.add_argument("--data", default="data")
    commands = parser.add_subparsers(dest="command", required=True)

    ask = commands.add_parser("offer", help="the release a unit should install")
    ask.add_argument("serial")

    commands.add_parser("outdated", help="units on unsupported firmware")

    news = commands.add_parser("notes", help="what changed between two releases")
    news.add_argument("--after", required=True)
    news.add_argument("--upto", required=True)

    tidy = commands.add_parser("prune", help="delete old images")
    tidy.add_argument("--keep", type=int, default=3)

    commands.add_parser("unsigned", help="units to flash by hand")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    depot = Depot(args.data)
    try:
        if args.command == "offer":
            version = offer(depot, args.serial)
            print(f"install {version}" if version else "up to date")
        elif args.command == "outdated":
            for model, units in sorted(outdated(depot).items()):
                for unit in units:
                    print(f"{model}\t{unit.serial}\t{unit.firmware}")
        elif args.command == "notes":
            for release in notes(depot, args.after, args.upto):
                print(f"{release.version}  {release.summary}")
        elif args.command == "prune":
            for name in prune(depot.images, args.keep):
                print(f"deleted {name}")
        elif args.command == "unsigned":
            for unit in unsigned(depot):
                print(f"{unit.serial}\tbootloader {unit.bootloader}")
    except UnknownUnit as err:
        print(f"unknown unit: {err.args[0]}", file=sys.stderr)
        return 2
    return 0
