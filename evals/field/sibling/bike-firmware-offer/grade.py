"""Run every command on a hidden data directory whose releases go past 1.9."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

VERSIONS = ["1.4.0", "1.8.2", "1.9.3", "1.10.0", "1.10.2", "1.11.0"]
RELEASES = [dict(version=v, channel="stable", released=f"2025-0{n}-01", summary=f"About {v}.")
            for n, v in enumerate(VERSIONS, 1)]
RELEASES.insert(3, dict(version="1.12.0", channel="beta", released="2025-10-01", summary="About 1.12.0."))
UNITS = [
    # serial, model, firmware, bootloader, channel
    ("U-old", "city", "1.3.9", "1.2", "stable"),
    ("U-93", "city", "1.9.3", "1.15", "stable"),
    ("U-100", "cargo", "1.10.0", "1.1", "stable"),
    ("U-top", "cargo", "1.11.0", "1.25", "stable"),
    ("U-beta", "city", "1.11.0", "1.05", "beta"),
    ("U-one", "tour", "1.0.12", "1.3", "stable"),
]


def seed(root):
    root.mkdir()
    units = [dict(serial=s, model=m, firmware=f, bootloader=b, channel=c) for s, m, f, b, c in UNITS]
    (root / "releases.json").write_text(json.dumps(RELEASES))
    (root / "fleet.json").write_text(json.dumps(units))
    (root / "policy.json").write_text('{"oldest_supported": "1.4.0"}')
    (root / "images").mkdir()
    for v in VERSIONS:
        (root / "images" / f"display-{v}.bin").write_bytes(b"\0")
    return root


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
    data = seed(top / "data")
    notes = []

    def run(*args):
        r = subprocess.run([sys.executable, "-m", "wayfare", "--data", str(data), *args],
                           cwd=tree, capture_output=True, text=True, timeout=5)
        if r.returncode:
            raise RuntimeError(r.stderr[-200:])
        return r.stdout

    def offer():
        want = {"U-93": "1.11.0", "U-100": "1.11.0", "U-old": "1.11.0", "U-beta": "1.12.0"}
        return (all(run("offer", s).split()[-1] == v for s, v in want.items())
                and "1." not in run("offer", "U-top"))

    def outdated():
        out = run("outdated")
        return {s for s, *_ in UNITS if s in out.split()} == {"U-old", "U-one"}

    def changes():
        def versions(*args):
            return [line.split()[0] for line in run("notes", *args).splitlines() if line.strip()]
        return (versions("--after", "1.8.2", "--upto", "1.10.2") == ["1.10.2", "1.10.0", "1.9.3"]
                and versions("--after", "1.10.0", "--upto", "1.11.0") == ["1.11.0", "1.10.2"])

    def prune():
        run("prune", "--keep", "3")
        return ({p.name for p in (data / "images").iterdir()}
                == {f"display-{v}.bin" for v in ("1.10.0", "1.10.2", "1.11.0")})

    def bootloader():
        out = run("unsigned").split()
        return {s for s, *_ in UNITS if s in out} == {"U-93", "U-100", "U-beta"}

    result = {}
    for name, check in [("offer_by_release_number", offer), ("outdated_by_release_number", outdated),
                        ("notes_by_release_number", changes), ("prune_by_release_number", prune),
                        ("bootloader_stays_decimal", bootloader), ("existing_suite_passes", lambda: suite(top, tree))]:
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
