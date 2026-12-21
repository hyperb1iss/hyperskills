"""Reading, writing and displaying moments in time."""

from datetime import datetime, timezone
from zoneinfo import ZoneInfo


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def parse(text: str) -> datetime:
    """Parse an ISO timestamp from the data file into an aware UTC datetime."""
    moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc)


def stamp(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def local(clinic, moment: datetime) -> datetime:
    """The same moment on the clock on the clinic's wall."""
    return moment.astimezone(ZoneInfo(clinic.tz))
