"""Checks made before a new appointment is accepted."""

from datetime import timedelta

from .clock import local


def conflicts(store, clinic_id, provider_id, starts_at, minutes):
    """Active appointments that overlap the proposed slot for a provider."""
    ends_at = starts_at + timedelta(minutes=minutes)
    return [
        a
        for a in store.appointments(clinic_id)
        if a.active
        and a.provider_id == provider_id
        and a.starts_at < ends_at
        and starts_at < a.starts_at + timedelta(minutes=a.minutes)
    ]


def within_hours(clinic, starts_at, minutes) -> bool:
    begin = local(clinic, starts_at)
    end = local(clinic, starts_at + timedelta(minutes=minutes))
    return (
        begin.date() == end.date()
        and clinic.opens <= begin.time()
        and end.time() <= clinic.closes
    )
