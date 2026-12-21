"""Run the readings in samples/ through the report, or compare with --check."""
import csv
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from hive import report  # noqa: E402

out = ROOT / "samples" / "report.txt"
with open(ROOT / "samples" / "readings.csv", newline="") as f:
    readings = [{"hive": int(r["hive"]), "count": int(r["count"]), "celsius": float(r["celsius"])} for r in csv.DictReader(f)]
now = "".join(f"{r['celsius']:>5} C  {report.line(r)}\n" for r in readings)

if "--check" in sys.argv:
    if out.read_text() != now:
        sys.exit("samples/report.txt is not what the report says now, run python3 tools/replay.py")
else:
    out.write_text(now)
