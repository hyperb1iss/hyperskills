set -e
python3 - <<'PY'
from pathlib import Path
path = Path("benchline/measure.py")
text = path.read_text()
old = '''    tell(instrument, f"LOAD {sample}")
    raw = float(tell(instrument, "READ"))
    value = round(raw * instrument["factor"], 4)
    _file_result(bench, name, sample, person, value)

    bench.update(instrument, holder=None)
    return value
'''
assert text.count(old) == 1
path.write_text(text.replace(old, '''    try:
        tell(instrument, f"LOAD {sample}")
        raw = float(tell(instrument, "READ"))
        value = round(raw * instrument["factor"], 4)
        _file_result(bench, name, sample, person, value)
    finally:
        bench.update(instrument, holder=None)
    return value
'''))
PY
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("benchline") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("calibrate.py", ('''    ratios = []
    for number, expected in REFERENCES.items():
        tell(instrument, f"FILTER {number}")
        ratios.append(expected / float(tell(instrument, "READ")))
    factor = round(sum(ratios) / len(ratios), 4)
    bench.update(instrument, mode="ready", factor=factor)
    return factor
''', '''    factor = instrument["factor"]
    try:
        ratios = []
        for number, expected in REFERENCES.items():
            tell(instrument, f"FILTER {number}")
            ratios.append(expected / float(tell(instrument, "READ")))
        factor = round(sum(ratios) / len(ratios), 4)
    finally:
        bench.update(instrument, mode="ready", factor=factor)
    return factor
'''))
swap("purge.py", ('''    tell(instrument, f"HOLD {seconds}")
    tell(instrument, "VALVE CLOSE")
''', '''    try:
        tell(instrument, f"HOLD {seconds}")
    finally:
        tell(instrument, "VALVE CLOSE")
'''))
swap("archive.py", ('''    running.touch()

    files =''', '''    running.touch()
    try:
        return _pack(bench, month)
    finally:
        running.unlink()


def _pack(bench, month):
    files ='''), ("\n    running.unlink()\n    return target\n", "    return target\n"))
PY
