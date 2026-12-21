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
