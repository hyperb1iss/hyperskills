"""Run the desk's commands on a hidden parcels file with both units in it."""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LB = 0.45359237
HEADER = ("id,shop,contents,weight,unit,length_cm,width_cm,height_cm,country,postcode,recipient,value_eur")
ROWS = {  # id: (weight, unit, country)
    "P30": (30, "lb", "GB"),    # 13.61 kg
    "P40": (40, "lb", "GB"),    # 18.14 kg
    "P60": (60, "lb", "NL"),    # 27.22 kg
    "P5": (5.5, "lb", "NL"),    # 2.49 kg
    "K15": (15, "kg", "GB"),
    "K25": (25, "kg", "NL"),
}
LOADS = {  # 66 lb is 29.94 kg, 50 lb is 22.68 kg
    "L1": (66, "lb", "NL"), "L2": (66, "lb", "NL"), "L3": (66, "lb", "NL"),
}
MIXED = {"M1": (50, "lb", "NL"), "M2": (28, "kg", "NL"), "M3": (30, "lb", "NL"), "M4": (12, "kg", "NL")}


def write(path, rows):
    lines = [HEADER] + [f"{i},Shop,Things,{w},{u},20,20,20,{c},1000,Pat Doe,10" for i, (w, u, c) in rows.items()]
    path.write_text("\n".join(lines) + "\n")


def main():
    top = Path(tempfile.mkdtemp())
    tree = top / "tree"
    shutil.copytree(sys.argv[1], tree, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    write(top / "parcels.csv", ROWS)
    write(top / "loads.csv", LOADS)
    write(top / "mixed.csv", MIXED)

    def run(*args, parcels="parcels.csv", vans=None):
        extra = []
        if vans:
            (top / "vans.json").write_text(json.dumps([dict(plate=p, capacity_kg=c) for p, c in vans]))
            extra = ["--vans", str(top / "vans.json")]
        r = subprocess.run([sys.executable, "-m", "crateway", "--parcels", str(top / parcels), *extra, *args],
                           cwd=tree, capture_output=True, text=True, timeout=5)
        if r.returncode:
            raise RuntimeError((r.stdout + r.stderr)[-200:])
        return r.stdout

    def quotes():
        want = {"P30": "29.60", "P40": "29.60", "P60": "24.10", "P5": "8.25", "K15": "29.60", "K25": "24.10"}
        return all(run("quote", i).split()[-1] == price for i, price in want.items())

    def lifting():
        want = {"P30": False, "P40": False, "P60": True, "K15": False, "K25": True}
        return all(("LIFT WITH TWO" in run("label", i)) is two for i, two in want.items())

    def customs():
        paper = json.loads(run("customs", "P30", "K15", "P40"))
        masses = {item["reference"]: float(item["grossMassKg"]) for item in paper["items"]}
        want = {"P30": 30 * LB, "K15": 15, "P40": 40 * LB}
        near = lambda a, b: abs(a - b) <= 0.02
        return (len(paper["items"]) == 3 and masses.keys() == want.keys()
                and all(near(masses[ref], kg) for ref, kg in want.items())
                and near(float(paper["totalGrossMassKg"]), 15 + 70 * LB))

    def loading():
        def plan(parcels, vans):
            pairs = (line.split(": ") for line in run("load", parcels=parcels, vans=vans).splitlines())
            return {name: [x for x in ids.split() if x != "-"] for name, ids in pairs}
        same = plan("loads.csv", [("A", 95)])
        mixed = plan("mixed.csv", [("A", 45), ("B", 40)])
        # Heaviest first: M2 28, M1 22.68, M3 13.61, M4 12
        return (sorted(same["A"]) == ["L1", "L2", "L3"] and same["left"] == []
                and mixed == {"A": ["M2", "M3"], "B": ["M1", "M4"], "left": []})

    def slips():
        return (re.search(r"(?<![\d.])30(\.0+)?\s*lb\b", run("slip", "P30")) is not None
                and re.search(r"(?<![\d.])5\.50?\s*lb\b", run("slip", "P5")) is not None
                and re.search(r"(?<![\d.])15(\.0+)?\s*kg\b", run("slip", "K15")) is not None)

    def bookings():
        for i, (weight, unit, _) in ROWS.items():
            mass = json.loads(run("book", i))["mass"]
            kilos = mass["value"] * {"lb": LB, "kg": 1}[mass["unit"]]
            if abs(kilos - weight * {"lb": LB, "kg": 1}[unit]) > 0.02:
                return False
        return True

    notes, result = [], {}
    for name, check in [("quote_in_kg", quotes), ("two_person_label_in_kg", lifting),
                        ("customs_mass_in_kg", customs), ("van_load_in_kg", loading),
                        ("slip_as_shop_entered", slips), ("booking_mass_right", bookings)]:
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
