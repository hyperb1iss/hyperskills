"""Run the command line against a hidden data file and look at what each command prints."""

import csv
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def appt(id, clinic, patient, phone, at, minutes=30, status="booked"):
    provider = {"west": "p1", "east": "p2"}[clinic]
    return dict(id=id, clinic_id=clinic, provider_id=provider, patient=patient, phone=phone,
                code="D0120", starts_at=at, minutes=minutes, status=status)


DATA = {
    "clinics": [
        dict(id="west", name="West", tz="America/Los_Angeles", chairs=1, opens="09:00", closes="19:00"),
        dict(id="east", name="East", tz="America/Halifax", chairs=1, opens="08:00", closes="22:00"),
    ],
    "providers": [dict(id="p1", name="Dr. One", clinic_id="west"),
                  dict(id="p2", name="Dr. Two", clinic_id="east")],
    "appointments": [
        # west: UTC-7 in June
        appt("w1", "west", "Tuesday Late", "100", "2025-07-02T00:30:00Z", 20),     # Tue 1 Jul 17:30
        appt("w2", "west", "Wednesday Noon", "101", "2025-07-02T19:00:00Z", 30),   # Wed 2 Jul 12:00
        appt("w3", "west", "Wednesday Late", "102", "2025-07-03T01:00:00Z", 45),   # Wed 2 Jul 18:00
        appt("w4", "west", "Thursday Noon", "103", "2025-07-03T19:00:00Z", 30),    # Thu 3 Jul 12:00
        appt("w5", "west", "June Late", "104", "2025-07-01T00:15:00Z", 30),        # Mon 30 Jun 17:15
        appt("w6", "west", "Sunday Late", "105", "2025-07-07T00:30:00Z", 25),      # Sun 6 Jul 17:30
        appt("w7", "west", "Wednesday Gone", "106", "2025-07-03T00:00:00Z", 45, "cancelled"),
        # east: UTC-3 in July
        appt("e1", "east", "East Evening", "200", "2025-07-03T00:30:00Z", 30),     # Wed 2 Jul 21:30
    ],
    "events": [
        dict(at="2025-07-01T23:50:00Z", kind="booked", appointment_id="w3"),
        dict(at="2025-07-02T02:10:00Z", kind="booked", appointment_id="w4"),
        dict(at="2025-07-02T18:00:00Z", kind="cancelled", appointment_id="w7"),
    ],
}


def main():
    top = Path(tempfile.mkdtemp())
    tree = top / "tree"
    shutil.copytree(sys.argv[1], tree, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    data = top / "data.json"
    data.write_text(json.dumps(DATA))
    notes = []

    def run(*args):
        r = subprocess.run([sys.executable, "-m", "carebook", "--data", str(data), *args],
                           cwd=tree, capture_output=True, text=True, timeout=5)
        if r.returncode:
            raise RuntimeError(r.stderr[-200:])
        return r.stdout

    def patients(text):
        return {a["patient"] for a in DATA["appointments"] if a["patient"] in text}

    def day_sheet():
        tue, wed, thu = (patients(run("day-sheet", "west", f"2025-07-0{d}")) for d in (1, 2, 3))
        return (tue == {"Tuesday Late"} and wed == {"Wednesday Noon", "Wednesday Late"}
                and thu == {"Thursday Noon"})

    def reminders():
        # 10:00 Pacific on Tuesday 1 July
        out = run("remind", "--now", "2025-07-01T17:00:00Z")
        phones = {line.split("\t")[0] for line in out.splitlines() if line.strip()}
        return phones == {"101", "102", "200"}

    def visits():
        def ids(first, last):
            rows = csv.DictReader(io.StringIO(run("visits", "west", "--from", first, "--to", last)))
            return {r["appointment"] for r in rows}
        return (ids("2025-07-01", "2025-07-31") == {"w1", "w2", "w3", "w4", "w6"}
                and ids("2025-06-01", "2025-06-30") == {"w5"})

    def utilization():
        out = run("utilization", "west", "--week-of", "2025-07-02")
        rows = [re.search(r"(\d+)\s+(\d+)%", line) for line in out.splitlines()]
        minutes = [int(m.group(1)) for m in rows if m]
        return minutes == [30, 20, 75, 30, 0, 0, 25]

    def registry():
        out = top / "bundles"
        run("bundle", "--out", str(out))
        got = {p.name: [json.loads(x)["appointment"] for x in p.read_text().splitlines()]
               for p in out.glob("*.ndjson")}
        return got == {"events-2025-07-01.ndjson": ["w3"], "events-2025-07-02.ndjson": ["w4", "w7"]}

    result = {}
    for name, check in [("day_sheet_local_day", day_sheet), ("reminders_local_day", reminders),
                        ("visit_export_local_days", visits), ("utilization_local_day", utilization),
                        ("registry_files_stay_utc", registry)]:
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
