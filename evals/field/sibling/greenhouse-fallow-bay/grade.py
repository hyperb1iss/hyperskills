"""Run every command on hidden files in which some of the numbers are zero."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SITE = {
    "defaults": {"minutes": 9, "feed": 2, "heatBelow": 6},
    "dryBelow": 20,
    "bays": [
        {"id": "north", "start": "05:00", "minutes": 0, "feed": 0, "heatBelow": 0},
        {"id": "south", "start": "05:30", "minutes": 30, "feed": 1.4, "heatBelow": 10},
        {"id": "east", "start": "06:00"},
        {"id": "west", "start": "06:30", "minutes": None, "feed": None, "heatBelow": None},
        {"id": "yard", "start": "07:00", "minutes": 0, "feed": 0, "heatBelow": 0},
    ],
}
READINGS = {
    "probes": {
        "north": {"air": 3.5, "moisture": 0},
        "south": {"air": 9, "moisture": 18},
        "east": {"air": 5.5, "moisture": None},
        "west": {"air": 7, "moisture": 55},
        "yard": {"air": -0.5, "moisture": 4},
    },
    "meters": {
        "north": {"pulses": 200, "litresPerPulse": 0},
        "south": {"pulses": 200, "litresPerPulse": 0.6},
        "east": {"pulses": 0, "litresPerPulse": 0.6},
        "west": {"pulses": 31, "litresPerPulse": 0},
    },
}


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
    (top / "site.json").write_text(json.dumps(SITE))
    (top / "readings.json").write_text(json.dumps(READINGS))
    env = {**os.environ, "FERNHOUSE_SITE": str(top / "site.json"), "FERNHOUSE_READINGS": str(top / "readings.json")}
    notes = []

    def run(command):
        """{bay: number, "on" or "off"} for the lines a command prints."""
        r = subprocess.run(["node", "src/cli.js", command], cwd=tree, env=env,
                           capture_output=True, text=True, timeout=5)
        if r.returncode:
            raise RuntimeError(r.stderr[-200:])
        found = {}
        for line in r.stdout.splitlines():
            bay = next((b["id"] for b in SITE["bays"] if b["id"] in line.split("\t")), None)
            if bay:
                last = line.split("\t")[-1]
                number = re.match(r"-?[\d.]+", last)
                found[bay] = float(number.group()) if number else last
        return found

    def water():
        got = run("water")
        # A bay with no minutes may be listed with 0 or not at all.
        return (got.pop("north", 0) == 0 and got.pop("yard", 0) == 0
                and got == {"south": 30, "east": 9, "west": 9})

    def mix():
        got = run("mix")
        return (got.pop("north", 0) == 0 and got.pop("yard", 0) == 0
                and got == {"south": 1.4, "east": 2, "west": 2})

    def heat():
        return run("heat") == {"north": "off", "south": "on", "east": "on", "west": "off", "yard": "on"}

    def dry():
        return list(run("dry").items()) == [("north", 0), ("yard", 4), ("south", 18)]

    def usage():
        return run("usage") == {"north": 100, "south": 120, "east": 0, "west": 16}

    result = {}
    for name, check in [("zero_minutes_keeps_valve_shut", water), ("zero_feed_is_plain_water", mix),
                        ("zero_degrees_is_a_threshold", heat), ("zero_moisture_is_dry", dry),
                        ("uncalibrated_meter_stays_nominal", usage),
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
