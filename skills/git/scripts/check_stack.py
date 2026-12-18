"""Compare a stack in the current gh repository with reviewed PR heads, read-only."""

import argparse
import json
import subprocess


def read_api(resource: str) -> dict:
    output = subprocess.check_output(["gh", "api", "repos/{owner}/{repo}/" + resource])
    return json.loads(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stack", type=int, help="stack number, even for a partial merge")
    parser.add_argument("approved", nargs="+", metavar="PR@SHA", help="unmerged PRs, bottom first")
    parser.add_argument("--prefix", action="store_true", help="check through the last approved PR")
    args = parser.parse_args()

    members = read_api(f"stacks/{args.stack}")["pull_requests"]
    actual = []
    for member in members:
        number = member["number"]
        pr = read_api(f"pulls/{number}")
        if pr["merged"]:
            continue
        if pr["state"] != "open":
            raise SystemExit(f"PR {number} is closed without merging")
        actual.append(f"{number}@{pr['head']['sha']}")
        if args.prefix and len(actual) == len(args.approved):
            break

    if actual != args.approved:
        raise SystemExit(f"Reviewed heads differ from stack {args.stack}. Found {actual}")
    if args.prefix:
        print(f"Checked stack {args.stack} through PR {number} (interactive selection only)")
    else:
        print(f"Checked whole stack {args.stack}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError, ValueError, KeyError, TypeError) as exc:
        raise SystemExit(f"Could not check the stack. {exc}") from exc
