import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from wayfare.cli import main  # noqa: E402

RELEASES = [
    ("1.6.4", "stable", "Odometer fix."),
    ("1.7.0", "stable", "Turn arrows."),
    ("1.8.2", "stable", "Battery life."),
    ("1.9.0", "beta", "Trip summary."),
]
UNITS = [
    ("WF-1", "city", "1.7.0", "1.1", "stable"),
    ("WF-2", "city", "1.8.2", "1.2", "stable"),
    ("WF-3", "cargo", "1.8.2", "1.15", "beta"),
    ("WF-4", "cargo", "1.5.1", "1.25", "stable"),
]


@pytest.fixture
def data(tmp_path):
    releases = [
        dict(version=v, channel=c, released="2025-05-12", summary=s) for v, c, s in RELEASES
    ]
    units = [
        dict(serial=s, model=m, firmware=f, bootloader=b, channel=c) for s, m, f, b, c in UNITS
    ]
    (tmp_path / "releases.json").write_text(json.dumps(releases))
    (tmp_path / "fleet.json").write_text(json.dumps(units))
    (tmp_path / "policy.json").write_text('{"oldest_supported": "1.6.0"}')
    (tmp_path / "images").mkdir()
    for version, _, _ in RELEASES:
        (tmp_path / "images" / f"display-{version}.bin").write_bytes(b"\0")
    return tmp_path


@pytest.fixture
def run(data, capsys):
    def run(*args):
        code = main(["--data", str(data), *args])
        assert code == 0
        return capsys.readouterr().out.splitlines()

    return run
