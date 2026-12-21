"""Text messages for people who are due in tomorrow."""

from datetime import timedelta

from .clock import local

TEXT = "{clinic}: you're booked in tomorrow at {time} with {provider}. Reply C to cancel."


def due(store, now):
    """Yield (phone, message) for every active appointment that is tomorrow."""
    tomorrow = f"{now + timedelta(days=1):%Y-%m-%d}"
    for clinic in store.clinics():
        for a in store.appointments(clinic.id):
            if not a.active:
                continue
            if a.starts_at.isoformat().startswith(tomorrow):
                yield a.phone, _message(store, clinic, a)


def _message(store, clinic, appointment):
    at = local(clinic, appointment.starts_at)
    return TEXT.format(
        clinic=clinic.name,
        time=f"{at:%I:%M %p}".lstrip("0"),
        provider=store.provider(appointment.provider_id).name,
    )
