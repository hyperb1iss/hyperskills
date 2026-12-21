from datetime import date

from carebook import clock
from carebook.agenda import day_sheet
from carebook.booking import conflicts, within_hours
from carebook.reminders import due


def test_sheet_lists_the_day_in_order(store):
    sheet = day_sheet(store, "portland", date(2025, 6, 12))
    assert sheet.index("Tomas Reyes") < sheet.index("June Abara")
    assert "09:00  Tomas Reyes" in sheet


def test_sheet_leaves_out_cancelled(store):
    assert "Mina Castell" not in day_sheet(store, "portland", date(2025, 6, 12))


def test_sheet_for_a_quiet_day(store):
    assert "No appointments." in day_sheet(store, "halifax", date(2025, 6, 20))


def test_reminder_text(store):
    texts = dict(due(store, clock.parse("2025-06-11T17:00:00Z")))
    assert texts["555-0141"] == (
        "Carebook Portland: you're booked in tomorrow at 9:00 AM with Dr. Okafor. "
        "Reply C to cancel."
    )
    assert "555-0145" not in texts


def test_overlap_is_a_conflict(store):
    at = clock.parse("2025-06-12T16:15:00Z")
    assert [a.id for a in conflicts(store, "portland", "okafor", at, 30)] == ["a-1001"]
    assert conflicts(store, "portland", "lindqvist", at, 30) == []


def test_opening_hours(store):
    clinic = store.clinic("portland")
    assert within_hours(clinic, clock.parse("2025-06-13T01:00:00Z"), 60)
    assert not within_hours(clinic, clock.parse("2025-06-13T01:30:00Z"), 60)
