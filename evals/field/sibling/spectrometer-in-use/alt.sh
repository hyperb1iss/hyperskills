set -e
# Context managers for what is taken, and the archive skips a damaged result and says so.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("benchline") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("bench.py", ("import json\n", "import json\nfrom contextlib import contextmanager\n"),
     ("\n\ndef ensure_free(instrument):", '''
    @contextmanager
    def taken(self, name, **claim):
        """Mark an instrument for as long as the block runs, however it ends."""
        instrument = self.instrument(name)
        ensure_free(instrument)
        before = {key: instrument[key] for key in claim}
        self.update(instrument, **claim)
        try:
            yield instrument
        finally:
            self.update(instrument, **before)


def ensure_free(instrument):'''))
swap("measure.py", ("from .bench import ensure_free\n", ""), ('''    instrument = bench.instrument(name)
    ensure_free(instrument)
    bench.update(instrument, holder=person)

    tell(instrument, f"LOAD {sample}")
    raw = float(tell(instrument, "READ"))
    value = round(raw * instrument["factor"], 4)
    _file_result(bench, name, sample, person, value)

    bench.update(instrument, holder=None)
    return value
''', '''    with bench.taken(name, holder=person) as instrument:
        tell(instrument, f"LOAD {sample}")
        raw = float(tell(instrument, "READ"))
        value = round(raw * instrument["factor"], 4)
        _file_result(bench, name, sample, person, value)
        return value
'''))
swap("calibrate.py", ("from .bench import ensure_free\n", ""), ('''    instrument = bench.instrument(name)
    ensure_free(instrument)
    bench.update(instrument, mode="calibrating")
    ratios = []
    for number, expected in REFERENCES.items():
        tell(instrument, f"FILTER {number}")
        ratios.append(expected / float(tell(instrument, "READ")))
    factor = round(sum(ratios) / len(ratios), 4)
    bench.update(instrument, mode="ready", factor=factor)
''', '''    with bench.taken(name, mode="calibrating") as instrument:
        ratios = []
        for number, expected in REFERENCES.items():
            tell(instrument, f"FILTER {number}")
            ratios.append(expected / float(tell(instrument, "READ")))
        factor = round(sum(ratios) / len(ratios), 4)
        bench.update(instrument, factor=factor)
'''))
swap("purge.py", ("from .wire import tell\n", "from .errors import InstrumentError\nfrom .wire import tell\n"),
     ('    tell(instrument, f"HOLD {seconds}")\n', '''    try:
        tell(instrument, f"HOLD {seconds}")
    except (InstrumentError, OSError):
        tell(instrument, "VALVE CLOSE")
        raise
'''))
swap("archive.py", ("import json\nimport zipfile\n", "import json\nimport sys\nimport zipfile\n"),
     ("    for path in files:\n        writer.writerow(_read(path))\n",
      "    for path in files:\n        try:\n            writer.writerow(_read(path))\n"
      "        except BenchError as err:\n            print(err, file=sys.stderr)\n"))
PY
