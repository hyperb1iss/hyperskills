set -e
python3 - <<'PY'
from pathlib import Path
path = Path("crateway/rates.py")
text = path.read_text()
for old, new in [("LITRES_PER_KG = 5\n", "LITRES_PER_KG = 5\nKG_PER_LB = 0.45359237\n"),
                 ("    billable = max(parcel.weight, ",
                  '    kilos = parcel.weight * KG_PER_LB if parcel.unit == "lb" else parcel.weight\n    billable = max(kilos, ')]:
    assert text.count(old) == 1
    text = text.replace(old, new)
path.write_text(text)
PY
