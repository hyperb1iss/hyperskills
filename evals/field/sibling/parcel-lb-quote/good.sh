set -e
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("crateway") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("parcels.py", ('UNITS = ("kg", "lb")\n', 'KG_PER_UNIT = {"kg": 1, "lb": 0.45359237}\n'),
     ('not in UNITS:', 'not in KG_PER_UNIT:'),
     ("    @property\n    def litres", "    @property\n    def kilos(self) -> float:\n        return self.weight * KG_PER_UNIT[self.unit]\n\n    @property\n    def litres"))
swap("rates.py", ("max(parcel.weight,", "max(parcel.kilos,"))
swap("labels.py", ("if parcel.weight >= TWO_PEOPLE_FROM", "if parcel.kilos >= TWO_PEOPLE_FROM"))
swap("customs.py", ("from dataclasses import asdict\n\n", ""),
     ("for number, row in enumerate(map(asdict, parcels), start=1):", "for number, parcel in enumerate(parcels, start=1):"),
     ('row["id"]', "parcel.id"), ('row["contents"]', "parcel.contents"), ('row["country"]', "parcel.country"),
     ("{row['weight']:.2f}", "{parcel.kilos:.2f}"), ("{row['value_eur']:.2f}", "{parcel.value_eur:.2f}"),
     ("sum(row.weight for row in parcels)", "sum(row.kilos for row in parcels)"))
path = Path("crateway/loading.py")
path.write_text(path.read_text().replace('attrgetter("weight")', 'attrgetter("kilos")').replace("parcel.weight <=", "parcel.kilos <="))
PY
