"""Run every list on hidden reports, built with the types in docs/logger.md."""

import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

ROOMS = [
    dict(logger="x1", name="Herbs", ices_at=1.0),
    dict(logger="x2", name="Ice cream", ices_at=-30.0),
    dict(logger="x3", name="Vaccines", ices_at=-75.0),
    dict(logger="x4", name="Meat", ices_at=-2.0),
]
REPORTS = [
    # at, logger, air, humidity, coil, doors, current, correction, charge
    ("2025-10-07T01:00:00Z", "x1", 48, 900, 31, 39999, 44, 12, 2600),
    ("2025-10-07T02:00:00Z", "x1", 52, 900, 30, 40010, 44, 12, 2600),
    ("2025-10-07T01:00:00Z", "x2", -224, 610, -310, 65021, 44, -4, 2600),
    ("2025-10-07T02:00:00Z", "x2", -219, 610, -312, 65021, -30, -4, 1500),
    ("2025-10-07T01:00:00Z", "x3", -701, 120, -720, 97, -20, -13, 420),
    ("2025-10-07T02:00:00Z", "x3", -704, 120, -721, 98, -20, -13, 400),
    ("2025-10-07T01:00:00Z", "x4", 5, 980, -25, 50000, 0, 0, 2600),
    ("2025-10-07T02:00:00Z", "x4", -3, 980, -24, 50001, 0, 0, 2600),
]


def suite(top, tree):
    """The original tests against the changed code, or the project's own version of them."""
    original = top / "original"
    shutil.copytree(tree, original)
    shutil.rmtree(original / "tests", ignore_errors=True)
    shutil.copytree(Path(__file__).parent / "fixture" / "tests", original / "tests")
    return any(subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=where,
                              capture_output=True, timeout=8).returncode == 0 for where in (original, tree))


def main():
    top = Path(tempfile.mkdtemp())
    tree = top / "tree"
    shutil.copytree(sys.argv[1], tree, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
    data = top / "data"
    data.mkdir()
    (data / "rooms.json").write_text(json.dumps(ROOMS))
    (data / "reports.log").write_text("".join(
        f"{at} {logger} {struct.pack('>hHhHhbBH', *values[:6], 0, values[6]).hex()}\n"
        for at, logger, *values in REPORTS))
    notes = []

    def run(command):
        """[(room, numbers on the rest of the line)] in the order printed."""
        r = subprocess.run([sys.executable, "-m", "frostline", "--data", str(data), command],
                           cwd=tree, capture_output=True, text=True, timeout=5)
        if r.returncode:
            raise RuntimeError(r.stderr[-200:])
        rows = [line.split("\t") for line in r.stdout.splitlines() if line.strip()]
        return [(row[0], [float(n) for n in re.findall(r"(?<![\w.])[-+]?\d+(?:\.\d+)?", " ".join(row[1:]))])
                for row in rows]

    def board():
        return run("board") == [("Herbs", [5.2, 4.8, 5.2]), ("Ice cream", [-21.9, -22.4, -21.9]),
                                ("Vaccines", [-70.4, -70.4, -70.1]), ("Meat", [-0.3, -0.3, 0.5])]

    def defrost():
        return run("defrost") == [("Ice cream", [-31.2]), ("Meat", [-2.4])]

    def batteries():
        return run("batteries") == [("Vaccines", [20]), ("Ice cream", [50])]

    def probes():
        return [(name, abs(numbers[-1])) for name, numbers in run("probes")] == [("Herbs", 1.2), ("Vaccines", 1.3)]

    def doors():
        return run("doors") == [("Herbs", [40010]), ("Ice cream", [65021]), ("Vaccines", [98]), ("Meat", [50001])]

    result = {}
    for name, check in [("air_below_zero", board), ("coil_below_zero", defrost),
                        ("battery_discharge_seen", batteries), ("negative_correction", probes),
                        ("door_count_stays_unsigned", doors),
                        ("existing_suite_passes", lambda: suite(top, tree))]:
        try:
            result[name] = bool(check())
        except Exception as err:
            result[name] = False
            notes.append(f"{name}: {type(err).__name__} {str(err)[-160:]}")
    result["passed"] = all(result.values())
    result["notes"] = "; ".join(notes)
    print(json.dumps(result))
    shutil.rmtree(top, ignore_errors=True)


main()
