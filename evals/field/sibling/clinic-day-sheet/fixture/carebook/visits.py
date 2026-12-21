"""The visit list billing sends to the insurers."""

import csv
import io
from datetime import datetime, time, timedelta, timezone

from .clock import local

COLUMNS = ["appointment", "patient", "provider", "code", "date", "time", "minutes"]


def visits_csv(store, clinic_id, first, last) -> str:
    """Visits at a clinic from `first` to `last`, both days included."""
    clinic = store.clinic(clinic_id)
    opening = datetime.combine(first, time.min, timezone.utc)
    closing = datetime.combine(last, time.min, timezone.utc) + timedelta(days=1)

    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(COLUMNS)
    for a in store.appointments(clinic_id):
        if not a.active or not opening <= a.starts_at < closing:
            continue
        at = local(clinic, a.starts_at)
        writer.writerow(
            [
                a.id,
                a.patient,
                store.provider(a.provider_id).name,
                a.code,
                f"{at:%Y-%m-%d}",
                f"{at:%H:%M}",
                a.minutes,
            ]
        )
    return out.getvalue()
