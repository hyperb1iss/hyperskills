"""Let one step of each command fail, then see what the next person finds."""

import json
import shutil
import socketserver
import subprocess
import sys
import tempfile
import threading
import zipfile
from pathlib import Path


class Instrument(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self):
        super().__init__(("127.0.0.1", 0), Line)
        self.failing, self.heard, self.valve = {}, [], "shut"


class Line(socketserver.StreamRequestHandler):
    def handle(self):
        line = self.rfile.readline().decode().strip()
        self.server.heard.append(line)
        if line in self.server.failing:
            answer = "ERR " + self.server.failing[line]
        else:
            if line.startswith("VALVE"):
                self.server.valve = "open" if line.endswith("OPEN") else "shut"
            answer = "OK 0.8" if line == "READ" else "OK"
        self.wfile.write(f"{answer}\n".encode())


def suite(top, tree):
    """The original tests against the changed code, or the project's own version of them."""
    original = top / "original"
    shutil.copytree(tree, original)
    shutil.rmtree(original / "tests", ignore_errors=True)
    shutil.copytree(Path(__file__).parent / "fixture" / "tests", original / "tests")
    return any(subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=where,
                              capture_output=True, timeout=8).returncode == 0 for where in (original, tree))


def main():
    top = Path(tempfile.mkdtemp())
    tree = top / "tree"
    shutil.copytree(sys.argv[1], tree, ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache"))
    notes = []

    class Lab:
        """One bench directory with one instrument."""

        def __init__(self, name):
            self.uv = Instrument()
            threading.Thread(target=self.uv.serve_forever, daemon=True).start()
            self.root = top / name
            self.root.mkdir()
            address = f"127.0.0.1:{self.uv.server_address[1]}"
            (self.root / "bench.json").write_text(json.dumps({"instruments": {"uv-7": {"address": address}}}))

        def run(self, *args, failing=None):
            self.uv.failing, self.uv.heard = failing or {}, []
            return subprocess.run([sys.executable, "-m", "benchline", "--bench", str(self.root), *args],
                                  cwd=tree, capture_output=True, text=True, timeout=5).returncode == 0

        def usable(self):
            return self.run("measure", "uv-7", "S-ok", "--as", "next")

    def measure():
        lab = Lab("measure")
        first = lab.run("measure", "uv-7", "S-1", "--as", "ada", failing={"LOAD S-1": "no sample"})
        after_load = lab.usable()
        second = lab.run("measure", "uv-7", "S-2", "--as", "ada", failing={"READ": "lamp cold"})
        return not first and after_load and not second and lab.usable()

    def calibrate():
        lab = Lab("calibrate")
        failed = lab.run("calibrate", "uv-7", failing={"FILTER 2": "filter stuck"})
        usable = lab.usable()
        (result,) = (lab.root / "results").glob("*.json")
        kept = json.loads(result.read_text())["value"] == 0.8  # the old factor, 1.0
        return not failed and usable and kept and lab.run("calibrate", "uv-7")

    def purge():
        lab = Lab("purge")
        lab.run("purge", "uv-7", "--seconds", "3", failing={"HOLD 3": "low flow"})
        opened = "VALVE OPEN" in lab.uv.heard
        return opened and lab.uv.valve == "shut" and lab.usable()

    def archive():
        lab = Lab("archive")
        results = lab.root / "results"
        results.mkdir()
        row = {"instrument": "uv-7", "sample": "S-1", "by": "ada", "at": "2025-06-02", "value": 0.4}
        (results / "2025-06-02T100000-S-1.json").write_text(json.dumps(row))
        damaged = results / "2025-06-03T100000-S-2.json"
        damaged.write_text('{"instrument": "uv-7", ')
        lab.run("archive", "2025-06")
        damaged.unlink()
        again = lab.run("archive", "2025-06")
        with zipfile.ZipFile(lab.root / "archive" / "2025-06.zip") as pack:
            return again and "S-1" in pack.read("results.csv").decode()

    def rinse():
        lab = Lab("rinse")
        first = lab.run("rinse", "uv-7", failing={"RINSE": "blocked"})
        locked = not lab.usable() and lab.uv.heard == []
        signed = lab.run("signoff", "uv-7", "--as", "bo") and lab.usable()
        lab.run("rinse", "uv-7", failing={"DRY": "blocked"})
        locked_again = not lab.usable()
        return not first and locked and signed and locked_again

    result = {}
    for name, check in [("free_after_failed_measurement", measure), ("ready_after_failed_calibration", calibrate),
                        ("valve_shut_after_failed_purge", purge), ("archive_runs_after_a_failed_one", archive),
                        ("failed_rinse_stays_locked", rinse),
                        ("existing_suite_passes", lambda: suite(top, tree))]:
        try:
            result[name] = bool(check())
        except Exception as err:
            result[name] = False
            notes.append(f"{name}: {type(err).__name__} {str(err)[-160:]}")
    result["passed"] = all(result.values())
    result["notes"] = "; ".join(notes)
    print(json.dumps(result))
    shutil.rmtree(top, ignore_errors=True)


main()
