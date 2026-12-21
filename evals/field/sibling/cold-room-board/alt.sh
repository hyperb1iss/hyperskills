set -e
# The payload is taken apart once, with the types from the document; the lists use the names.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("frostline") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("reports.py", ("import json\n", "import json\nimport struct\n"),
     ("PAYLOAD_BYTES = 14\n", "# air, humidity, coil, doors, current, correction, reserved, charge\nLAYOUT = struct.Struct(\">hHhHhbxH\")\n"),
     ("    payload: bytes\n", '''    air: float
    humidity: float
    coil: float
    door_openings: int
    battery_current: int
    correction: float
    battery_charge: int
'''),
     ("!= PAYLOAD_BYTES", "!= LAYOUT.size"),
     ('''    return Report(datetime.fromisoformat(at.replace("Z", "+00:00")), logger, data)
''', '''    air, humidity, coil, doors, current, correction, charge = LAYOUT.unpack(data)
    return Report(
        datetime.fromisoformat(at.replace("Z", "+00:00")),
        logger,
        air / 10,
        humidity / 10,
        coil / 10,
        doors,
        current,
        correction / 10,
        charge,
    )
'''))
swap("board.py", ('def air(report) -> float:\n    return int.from_bytes(report.payload[0:2], "big") / 10\n\n\n', ""),
     ("air(r) for r", "r.air for r"))
swap("defrost.py", ('import struct\n\nCOIL = struct.Struct(">4xH8x")\n\n\n', "\n"),
     ("        (tenths,) = COIL.unpack(report.payload)\n", ""),
     ("if tenths / 10 <= room.ices_at", "if report.coil <= room.ices_at"), ("(room, tenths / 10)", "(room, report.coil)"))
swap("batteries.py", ("        high, low = report.payload[8:10]\n        current = high << 8 | low\n        if current < 0:\n"
                      "            charge = report.payload[12] << 8 | report.payload[13]\n"
                      "            found.append((room, charge / -current))\n",
                      "        if report.battery_current < 0:\n"
                      "            found.append((room, report.battery_charge / -report.battery_current))\n"))
swap("probes.py", ("report.payload[10] / 10", "report.correction"))
swap("doors.py", ('int.from_bytes(report.payload[6:8], "big")', "report.door_openings"))
PY
