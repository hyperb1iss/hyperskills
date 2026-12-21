set -e
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("frostline") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("board.py", ('"big")', '"big", signed=True)'))
swap("defrost.py", ('">4xH8x"', '">4xh8x"'))
swap("batteries.py", ("        high, low = report.payload[8:10]\n        current = high << 8 | low\n",
                      '        current = int.from_bytes(report.payload[8:10], "big", signed=True)\n'))
swap("probes.py", ("    corrections = [(room, report.payload[10] / 10) for room, report in site.latest()]\n",
     '''    corrections = [
        (room, int.from_bytes(report.payload[10:11], "big", signed=True) / 10)
        for room, report in site.latest()
    ]
'''))
PY
