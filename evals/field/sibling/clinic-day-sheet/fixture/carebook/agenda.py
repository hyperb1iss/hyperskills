"""The day sheet the front desk prints."""

from .clock import local


def day_sheet(store, clinic_id, day) -> str:
    clinic = store.clinic(clinic_id)
    rows = [
        a
        for a in store.appointments(clinic_id)
        if a.active and a.starts_at.date() == day
    ]
    lines = [f"{clinic.name}  {day:%A %d %B %Y}", ""]
    if not rows:
        lines.append("No appointments.")
    for a in rows:
        provider = store.provider(a.provider_id)
        at = local(clinic, a.starts_at)
        lines.append(
            f"{at:%H:%M}  {a.patient:<24}{provider.name:<18}{a.minutes:>3} min  {a.code}"
        )
    lines += ["", f"{len(rows)} booked"]
    return "\n".join(lines)
