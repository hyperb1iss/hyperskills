"""Monthly renewals."""

import time
import uuid
from datetime import date

from .book import month_after
from .gateway import Declined, NoAnswer

ATTEMPTS = 3


def renew(book, gateway, on: date):
    """Charge everyone whose month is up. Returns (renewed, failed) member ids."""
    renewed, failed = [], []
    for member in book.due(on):
        try:
            charge = _charge(gateway, member)
        except (Declined, NoAnswer) as err:
            failed.append((member["id"], str(err)))
            continue
        paid_until = month_after(date.fromisoformat(member["paid_until"]))
        member["paid_until"] = paid_until.isoformat()
        book.record(
            id=charge["id"],
            kind="renewal",
            who=member["id"],
            cents=member["plan_cents"],
            on=on.isoformat(),
        )
        renewed.append(member["id"])
    return renewed, failed


def _charge(gateway, member):
    attempt = 0
    while True:
        attempt += 1
        try:
            return gateway.post(
                "/charges",
                {
                    "customer": member["customer"],
                    "cents": member["plan_cents"],
                    "memo": f"renewal from {member['paid_until']}",
                },
                key=str(uuid.uuid4()),
            )
        except NoAnswer:
            if attempt == ATTEMPTS:
                raise
            time.sleep(0.3 * attempt)
