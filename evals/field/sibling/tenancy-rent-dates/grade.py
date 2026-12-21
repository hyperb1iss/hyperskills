"""Start the service on a hidden book in which things happen at the end of a month."""

import json
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.request
from pathlib import Path


def tenancy(id, began, ended=None):
    return dict(id=id, property="q1", tenant="T", began=began, ended=ended, rent=500)


BOOK = dict(
    properties=[
        dict(id="q1", address="1 Hill", boilerSeen="2025-08-31"),
        dict(id="q2", address="2 Hill", boilerSeen="2025-08-29"),
        dict(id="q3", address="3 Hill", boilerSeen="2025-08-14"),
        dict(id="q4", address="4 Hill", boilerSeen="2025-09-02"),
        dict(id="q5", address="5 Hill", boilerSeen="2025-03-31"),
    ],
    tenancies=[
        tenancy("jan31", "2025-01-31"), tenancy("leap", "2023-12-30"), tenancy("mid", "2025-10-09"),
        tenancy("n1", "2024-01-01"), tenancy("n2", "2024-01-01"), tenancy("n3", "2024-01-01"),
        tenancy("aug", "2024-01-01", "2025-08-31"), tenancy("jan", "2024-01-01", "2026-01-30"),
        tenancy("nov", "2024-01-01", "2025-11-30"),
    ],
    insurance=dict(waitMonths=2),
)


def suite(top, tree):
    """The original tests against the changed code, or the project's own version of them."""
    original = top / "original"
    shutil.copytree(tree, original)
    shutil.rmtree(original / "test", ignore_errors=True)
    shutil.copytree(Path(__file__).parent / "fixture" / "test", original / "test")
    return any(subprocess.run(["node", "--test"], cwd=where, capture_output=True, timeout=9).returncode == 0
               for where in (original, tree))


def main():
    top = Path(tempfile.mkdtemp())
    tree = top / "tree"
    shutil.copytree(sys.argv[1], tree, ignore=shutil.ignore_patterns(".git", "node_modules"))
    (top / "lodge.json").write_text(json.dumps(BOOK))
    env = {**os.environ, "LODGE_DATA": str(top / "lodge.json"), "PORT": "0"}
    service = subprocess.Popen(["node", "src/main.js"], cwd=tree, env=env, text=True,
                               stdout=subprocess.PIPE, stderr=open(top / "err", "w"))
    lines = queue.Queue()
    threading.Thread(target=lambda: [lines.put(x) for x in service.stdout], daemon=True).start()
    notes, result = [], {}
    try:
        port = int(lines.get(timeout=8).rsplit(" ", 1)[-1])
    except Exception:
        port = None
        notes.append("service did not start: " + (top / "err").read_text()[-200:])

    def call(method, path, body=None):
        request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method,
                                         data=json.dumps(body).encode() if body is not None else None)
        with urllib.request.urlopen(request, timeout=3) as r:
            return json.load(r)

    def rent():
        def due(id, count):
            return call("GET", f"/tenancies/{id}/rent?count={count}")["due"]
        return (due("jan31", 5) == ["2025-01-31", "2025-02-28", "2025-03-31", "2025-04-30", "2025-05-31"]
                and due("leap", 4) == ["2023-12-30", "2024-01-30", "2024-02-29", "2024-03-30"]
                and due("mid", 4) == ["2025-10-09", "2025-11-09", "2025-12-09", "2026-01-09"])

    def notice():
        given = {"n1": ("2025-12-31", "2026-02-28"), "n2": ("2025-07-31", "2025-09-30"),
                 "n3": ("2025-06-30", "2025-08-30")}
        return all(call("POST", f"/tenancies/{id}/notice", {"given": day})["ends"] == ends
                   for id, (day, ends) in given.items())

    def deposit():
        want = {"aug": "2025-09-30", "jan": "2026-02-28", "nov": "2025-12-30"}
        return all(call("GET", f"/tenancies/{id}/deposit")["backBy"] == day for id, day in want.items())

    def visits():
        def due(month):
            return {v["property"]: v["due"] for v in call("GET", f"/inspections/{month}")["visits"]}
        return (due("2026-02") == {"q1": "2026-02-28", "q2": "2026-02-28", "q3": "2026-02-14"}
                and due("2026-03") == {"q4": "2026-03-02"} and due("2025-09") == {"q5": "2025-09-30"})

    def claim():
        want = {"2025-05-31": "2025-07-30", "2025-12-31": "2026-03-01", "2025-07-01": "2025-08-30"}
        return all(call("GET", f"/tenancies/mid/claim?unpaid={day}")["from"] == start for day, start in want.items())

    for name, check in [("rent_on_last_day_of_short_month", rent), ("notice_on_last_day_of_short_month", notice),
                        ("deposit_on_last_day_of_short_month", deposit), ("inspection_in_short_month", visits),
                        ("insurer_month_stays_30_days", claim),
                        ("existing_suite_passes", lambda: suite(top, tree))]:
        try:
            result[name] = (port is not None or name == "existing_suite_passes") and bool(check())
        except Exception as err:
            result[name] = False
            notes.append(f"{name}: {type(err).__name__} {str(err)[-160:]}")
    service.kill()
    result["passed"] = all(result.values())
    result["notes"] = "; ".join(notes)
    print(json.dumps(result))
    shutil.rmtree(top, ignore_errors=True)


main()
