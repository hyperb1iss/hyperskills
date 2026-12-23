"""Commands for drafts."""
import argparse
import pathlib

from .draft import cloth
from .files import FORMAT, load, save


def main(arguments=None):
    parser = argparse.ArgumentParser(prog="drafts")
    commands = parser.add_subparsers(dest="command", required=True)
    show = commands.add_parser("show", help="print the cloth")
    show.add_argument("file", type=pathlib.Path)
    convert = commands.add_parser("convert", help="save a draft in another format")
    convert.add_argument("file", type=pathlib.Path)
    convert.add_argument("new", type=pathlib.Path)
    convert.add_argument("--format", type=int, choices=range(1, FORMAT + 1), default=FORMAT)
    given = parser.parse_args(arguments)
    try:
        draft = load(given.file)
        if given.command == "convert":
            save(draft, given.new, given.format)
        else:
            print("\n".join(cloth(draft)))
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
