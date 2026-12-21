import json
from datetime import datetime, timezone

from .bench import ensure_free
from .wire import tell


def measure(bench, name, sample, person):
    """Read one sample and file the result. Returns the corrected absorbance."""
    instrument = bench.instrument(name)
    ensure_free(instrument)
    bench.update(instrument, holder=person)

    tell(instrument, f"LOAD {sample}")
    raw = float(tell(instrument, "READ"))
    value = round(raw * instrument["factor"], 4)
    _file_result(bench, name, sample, person, value)

    bench.update(instrument, holder=None)
    return value


def _file_result(bench, name, sample, person, value):
    now = datetime.now(timezone.utc)
    row = {"instrument": name, "sample": sample, "by": person, "at": now.isoformat(), "value": value}
    bench.results.mkdir(exist_ok=True)
    path = bench.results / f"{now:%Y-%m-%dT%H%M%S%f}-{sample}.json"
    path.write_text(json.dumps(row) + "\n", encoding="utf-8")
