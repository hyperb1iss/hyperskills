import argparse
import json
import sys

from .booking import booking
from .customs import NotNeeded, declaration
from .labels import label, slip
from .loading import load, read_vans
from .parcels import BadParcel, read_parcels
from .rates import TooHeavy, quote


def build_parser():
    parser = argparse.ArgumentParser(prog="crateway")
    parser.add_argument("--parcels", default="data/parcels.csv")
    parser.add_argument("--vans", default="data/vans.json")
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("quote", "label", "slip", "book"):
        commands.add_parser(name).add_argument("parcel")
    commands.add_parser("customs").add_argument("parcel", nargs="+")
    commands.add_parser("load")
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        parcels = read_parcels(args.parcels)
        if args.command == "quote":
            print(f"EUR {quote(parcels[args.parcel])}")
        elif args.command == "label":
            print(label(parcels[args.parcel]))
        elif args.command == "slip":
            print(slip(parcels[args.parcel]))
        elif args.command == "book":
            print(json.dumps(booking(parcels[args.parcel]), indent=2))
        elif args.command == "customs":
            print(json.dumps(declaration([parcels[i] for i in args.parcel]), indent=2))
        elif args.command == "load":
            vans = read_vans(args.vans)
            left = load(parcels.values(), vans)
            for van in vans:
                print(f"{van.plate}: {' '.join(p.id for p in van.parcels) or '-'}")
            print(f"left: {' '.join(p.id for p in left) or '-'}")
    except KeyError as err:
        print(f"no parcel {err.args[0]}", file=sys.stderr)
        return 2
    except (BadParcel, TooHeavy, NotNeeded) as err:
        print(err, file=sys.stderr)
        return 1
    return 0
