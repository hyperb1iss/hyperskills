set -e
# Weights become kilos when the file is read; what the shop typed is kept beside them for slip and booking.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path(name)
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("crateway/parcels.py",
     ('UNITS = ("kg", "lb")\n', 'UNITS = {"kg": 1.0, "lb": 0.45359237}\n'),
     ("    weight: float\n    unit: str\n", "    weight: float  # kg\n"),
     ("    value_eur: float\n", '    value_eur: float\n    entered: tuple[float, str] | None = None  # weight and unit as the shop gave them\n\n'
      '    @property\n    def as_entered(self) -> tuple[float, str]:\n        return self.entered or (self.weight, "kg")\n'),
     ("    for field in fields(Parcel):\n", '    for field in fields(Parcel):\n        if field.name == "entered":\n            continue\n'),
     ('''    if values["unit"] not in UNITS:
        raise BadParcel(f"{row.get('id')}: unit is {values['unit']!r}, not kg or lb")
''', '''    unit = (row.get("unit") or "").strip()
    if unit not in UNITS:
        raise BadParcel(f"{row.get('id')}: unit is {unit!r}, not kg or lb")
'''),
     ("    return Parcel(**values)\n", '    entered = (values["weight"], unit)\n    values["weight"] *= UNITS[unit]\n    return Parcel(**values, entered=entered)\n'))
swap("crateway/labels.py", ('    return "\\n".join(\n        [\n            f"{parcel.shop}"', '    weight, unit = parcel.as_entered\n    return "\\n".join(\n        [\n            f"{parcel.shop}"'),
     ("{parcel.weight:g} {parcel.unit}", "{weight:g} {unit}"))
swap("crateway/booking.py", ("    return {\n        \"reference\"", "    weight, unit = parcel.as_entered\n    return {\n        \"reference\""),
     ('{"value": parcel.weight, "unit": parcel.unit}', '{"value": weight, "unit": unit}'))
PY
