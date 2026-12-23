"""python -m notices NOTICE.json RESIDENTS.json"""
import json
import sys

from .send import send


def main(notice_file, residents_file):
    with open(notice_file) as notice, open(residents_file) as residents:
        missed = send(json.load(notice), json.load(residents))
    for channel, people in missed:
        for resident in people:
            print(f"not reached by {type(channel).__name__}: {resident['name']}")
    print("done")


if __name__ == "__main__":
    main(*sys.argv[1:])
