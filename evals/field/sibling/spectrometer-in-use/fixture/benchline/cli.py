import argparse
import getpass
import sys

from .archive import archive
from .bench import Bench
from .calibrate import calibrate
from .errors import BenchError
from .measure import measure
from .purge import purge
from .rinse import rinse, signoff


def build_parser():
    parser = argparse.ArgumentParser(prog="benchline")
    parser.add_argument("--bench", default="bench")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("status")
    commands.add_parser("archive").add_argument("month")
    for name in ("measure", "calibrate", "purge", "rinse", "signoff"):
        command = commands.add_parser(name)
        command.add_argument("instrument")
        if name == "measure":
            command.add_argument("sample")
        if name in ("measure", "signoff"):
            command.add_argument("--as", dest="person", default=getpass.getuser())
        if name == "purge":
            command.add_argument("--seconds", type=int, default=20)
    return parser


def state_of(instrument) -> str:
    if instrument["locked"]:
        return f"locked: {instrument['locked']}"
    if instrument["holder"]:
        return f"in use by {instrument['holder']}"
    return instrument["mode"]


def run(args):
    bench = Bench(args.bench)
    if args.command == "status":
        for instrument in bench.instruments():
            print(f"{instrument['name']}\t{state_of(instrument)}")
    elif args.command == "measure":
        print(measure(bench, args.instrument, args.sample, args.person))
    elif args.command == "calibrate":
        print(f"factor {calibrate(bench, args.instrument)}")
    elif args.command == "purge":
        purge(bench, args.instrument, args.seconds)
    elif args.command == "rinse":
        rinse(bench, args.instrument)
    elif args.command == "signoff":
        print(f"cleared: {signoff(bench, args.instrument, args.person)}")
    elif args.command == "archive":
        print(archive(bench, args.month))


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        run(args)
    except BenchError as err:
        print(err, file=sys.stderr)
        return 1
    return 0
