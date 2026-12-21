"""Booked minutes against available chair time for one week."""

from collections import Counter
from datetime import timedelta


def week_table(store, clinic_id, week_of):
    """Return [(day, booked minutes, percent of chair time)] for Monday to Sunday."""
    clinic = store.clinic(clinic_id)
    monday = week_of - timedelta(days=week_of.weekday())
    booked = Counter()
    for a in store.appointments(clinic_id):
        if a.active:
            booked[a.starts_at.toordinal()] += a.minutes

    table = []
    for offset in range(7):
        day = monday + timedelta(days=offset)
        minutes = booked[day.toordinal()]
        table.append((day, minutes, round(100 * minutes / clinic.chair_minutes)))
    return table


def render(table) -> str:
    lines = ["day         booked  used"]
    for day, minutes, percent in table:
        lines.append(f"{day:%a %d %b}  {minutes:>6}  {percent:>3}%")
    return "\n".join(lines)
