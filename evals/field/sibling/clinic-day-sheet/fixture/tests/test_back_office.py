import json
from datetime import date

import pytest

from carebook.registry import Rejected, check, write_bundles
from carebook.utilization import week_table
from carebook.visits import visits_csv


def test_visits_for_one_day(store):
    rows = visits_csv(store, "halifax", date(2025, 6, 12), date(2025, 6, 12)).splitlines()
    assert rows[1:] == ["a-2001,Owen Tait,Dr. Marsh,D0120,2025-06-12,10:00,30"]


def test_visits_outside_the_range(store):
    assert len(visits_csv(store, "halifax", date(2025, 7, 1), date(2025, 7, 31)).splitlines()) == 1


def test_week_starts_on_monday(store):
    table = week_table(store, "halifax", date(2025, 6, 12))
    assert table[0][0] == date(2025, 6, 9)
    assert [minutes for _, minutes, _ in table] == [0, 0, 0, 30, 0, 0, 0]


def test_bundles_follow_the_registry_day(store, tmp_path):
    paths = write_bundles(store, tmp_path)
    assert [p.name for p in paths] == ["events-2025-06-10.ndjson", "events-2025-06-11.ndjson"]
    second = [json.loads(line) for line in paths[1].read_text().splitlines()]
    assert [e["appointment"] for e in second] == ["a-1004", "a-1005"]


def test_registry_refuses_a_stray_event(tmp_path):
    path = tmp_path / "events-2025-06-10.ndjson"
    path.write_text('{"at": "2025-06-11T01:40:55Z", "kind": "booked", "appointment": "a-1004"}\n')
    with pytest.raises(Rejected):
        check(path)
