import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from frostline.cli import main  # noqa: E402

ROOMS = [
    {"logger": "cs-01", "name": "Dairy", "ices_at": 0.0},
    {"logger": "cs-02", "name": "Fruit", "ices_at": 1.0},
]
#                               air  hum  coil door cur  c r  charge
LOG = """\
2025-09-02T03:00:00Z cs-01 0029 0374 0016 a0f7 002d 02 00 0a28
2025-09-01T23:50:00Z cs-02 0051 0386 0023 4991 002d 09 00 0a28
2025-09-02T04:00:00Z cs-02 003e 0386 000a 4991 002d 09 00 0a28
2025-09-02T04:00:00Z cs-01 002b 0370 0017 c350 002d 02 00 0a28
2025-09-02T02:00:00Z cs-01 0033 0374 0016 a0f0 002d 02 00 0a28
"""


@pytest.fixture
def run(tmp_path, capsys):
    (tmp_path / "rooms.json").write_text(json.dumps(ROOMS))
    lines = (line.split() for line in LOG.splitlines())
    (tmp_path / "reports.log").write_text(
        "".join(f"{at} {logger} {''.join(payload)}\n" for at, logger, *payload in lines)
    )

    def run(command):
        assert main(["--data", str(tmp_path), command]) == 0
        return capsys.readouterr().out.splitlines()

    return run
