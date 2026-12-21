import argparse
import sys
from datetime import date

from . import agenda, clock, registry, reminders, utilization, visits
from .store import Store, UnknownClinic


def build_parser():
    parser = argparse.ArgumentParser(prog="carebook")
    parser.add_argument("--data", default="data/clinics.json")
    commands = parser.add_subparsers(dest="command", required=True)

    sheet = commands.add_parser("day-sheet", help="print one day's appointments")
    sheet.add_argument("clinic")
    sheet.add_argument("day", type=date.fromisoformat)

    remind = commands.add_parser("remind", help="text messages for tomorrow")
    remind.add_argument("--now", type=clock.parse, help="ISO time, defaults to the clock")

    billing = commands.add_parser("visits", help="visit list for billing, as CSV")
    billing.add_argument("clinic")
    billing.add_argument("--from", dest="first", type=date.fromisoformat, required=True)
    billing.add_argument("--to", dest="last", type=date.fromisoformat, required=True)

    usage = commands.add_parser("utilization", help="booked minutes for a week")
    usage.add_argument("clinic")
    usage.add_argument("--week-of", type=date.fromisoformat, required=True)

    bundle = commands.add_parser("bundle", help="event files for the registry")
    bundle.add_argument("--out", required=True)
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    store = Store.load(args.data)
    try:
        if args.command == "day-sheet":
            print(agenda.day_sheet(store, args.clinic, args.day))
        elif args.command == "remind":
            for phone, message in reminders.due(store, args.now or clock.utcnow()):
                print(f"{phone}\t{message}")
        elif args.command == "visits":
            sys.stdout.write(visits.visits_csv(store, args.clinic, args.first, args.last))
        elif args.command == "utilization":
            print(utilization.render(utilization.week_table(store, args.clinic, args.week_of)))
        elif args.command == "bundle":
            for path in registry.write_bundles(store, args.out):
                print(path)
    except UnknownClinic as err:
        print(f"unknown clinic: {err.args[0]}", file=sys.stderr)
        return 2
    return 0
