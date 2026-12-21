import csv
import io
import json
import zipfile

from .errors import BenchError, Unavailable

COLUMNS = ["at", "instrument", "sample", "by", "value"]


def archive(bench, month):
    """Pack a month's results and a list of them into one file. Returns its path."""
    bench.archive.mkdir(exist_ok=True)
    running = bench.archive / "RUNNING"
    if running.exists():
        raise Unavailable("the archive is being written by another run")
    running.touch()

    files = sorted(bench.results.glob(f"{month}-*.json"))
    listing = io.StringIO()
    writer = csv.DictWriter(listing, COLUMNS, lineterminator="\n")
    writer.writeheader()
    for path in files:
        writer.writerow(_read(path))
    target = bench.archive / f"{month}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as pack:
        pack.writestr("results.csv", listing.getvalue())
        for path in files:
            pack.write(path, path.name)

    running.unlink()
    return target


def _read(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as err:
        raise BenchError(f"{path.name} is damaged: {err}") from err
