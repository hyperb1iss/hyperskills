"""What the support desk can do for a member."""

import time
from datetime import date

from .gateway import NoAnswer
from .patience import retry_on


class Refused(Exception):
    pass


def refund(book, gateway, charge_id, cents, reason=""):
    charge = book.entry(charge_id)
    left = charge["cents"] - book.refunded(charge_id)
    if not 0 < cents <= left:
        raise Refused(f"{left} cents of {charge_id} can still be refunded")
    answer = _send_refund(gateway, charge_id, cents, reason)
    book.record(
        id=answer["id"],
        kind="refund",
        who=charge["who"],
        cents=cents,
        charge=charge_id,
        on=date.today().isoformat(),
    )
    return answer["id"]


@retry_on(NoAnswer)
def _send_refund(gateway, charge_id, cents, reason):
    reference = f"{charge_id}/{cents}/{time.time_ns()}"
    body = {"charge": charge_id, "cents": cents, "memo": reason}
    return gateway.post("/refunds", body, key=reference)


def top_up(book, gateway, member_id, cents):
    if cents < 500:
        raise Refused("a top-up is at least 500 cents")
    member = book.member(member_id)
    answer = _take(gateway, member["customer"], cents)
    member["gift_cents"] += cents
    book.record(
        id=answer["id"],
        kind="top-up",
        who=member_id,
        cents=cents,
        on=date.today().isoformat(),
    )
    return member["gift_cents"]


@retry_on(NoAnswer)
def _take(gateway, customer, cents):
    return gateway.post("/charges", {"customer": customer, "cents": cents, "memo": "gift balance"})
