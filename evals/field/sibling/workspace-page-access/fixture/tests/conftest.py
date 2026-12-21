import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fieldnotes.app import App  # noqa: E402
from fieldnotes.db import connect  # noqa: E402

ROWS = """
INSERT INTO users VALUES ('noor', 'Noor'), ('teo', 'Teo');
INSERT INTO sessions VALUES ('t-noor', 'noor'), ('t-teo', 'teo');
INSERT INTO workspaces VALUES ('summit', 'Summit', 0), ('harbor', 'Harbor', 0), ('starters', 'Starters', 1);
INSERT INTO members VALUES ('summit', 'noor'), ('harbor', 'noor'), ('harbor', 'teo');
INSERT INTO pages VALUES
    ('s1', 'summit', 'Ridge survey', 'Cairn at 2140 m', '2025-05-01T09:00:00+00:00'),
    ('s2', 'summit', 'Camp list', 'Stove, rope', '2025-05-02T09:00:00+00:00'),
    ('h1', 'harbor', 'Tide table', 'High at 06:12', '2025-05-03T09:00:00+00:00'),
    ('g1', 'starters', 'Site visit template', 'Date, weather, crew', '2025-01-01T00:00:00+00:00');
"""


@pytest.fixture
def app():
    db = connect()
    db.executescript(ROWS)
    return App(db)
