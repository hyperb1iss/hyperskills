import argparse
import os
import sys
from datetime import date

from .book import Book
from .cards import card_page
from .gateway import Declined, Gateway, GatewayError, NoAnswer
from .renewals import renew
from .roasters import pay_roasters
from .support import Refused, refund, top_up


def build_parser():
    parser = argparse.ArgumentParser(prog="roastclub")
    parser.add_argument("--book", default="data/book.json")
    commands = parser.add_subparsers(dest="command", required=True)

    renewals = commands.add_parser("renew", help="charge members whose month is up")
    renewals.add_argument("--on", type=date.fromisoformat, default=None)

    back = commands.add_parser("refund", help="give back all or part of a charge")
    back.add_argument("charge")
    back.add_argument("cents", type=int)
    back.add_argument("--reason", default="")

    gift = commands.add_parser("top-up", help="charge a member's card for gift balance")
    gift.add_argument("member")
    gift.add_argument("cents", type=int)

    commands.add_parser("pay-roasters", help="send every roaster what we owe")

    link = commands.add_parser("card-link", help="page where a member enters a new card")
    link.add_argument("member")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    book = Book.open(args.book)
    gateway = Gateway(os.environ["GATEWAY_URL"], os.environ.get("GATEWAY_KEY", ""))
    try:
        if args.command == "renew":
            renewed, failed = renew(book, gateway, args.on or date.today())
            print(f"{len(renewed)} renewed, {len(failed)} failed")
            for member_id, why in failed:
                print(f"  {member_id}: {why}")
            return 1 if failed else 0
        if args.command == "refund":
            print(refund(book, gateway, args.charge, args.cents, args.reason))
        elif args.command == "top-up":
            print(f"gift balance is now {top_up(book, gateway, args.member, args.cents)}")
        elif args.command == "pay-roasters":
            for name, cents in pay_roasters(book, gateway):
                print(f"{name}: {cents}")
        elif args.command == "card-link":
            print(card_page(gateway, book.member(args.member)))
    except (Refused, Declined, GatewayError, NoAnswer, LookupError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    return 0
