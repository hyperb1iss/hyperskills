"""Friday payments to the roasters."""

import time
import uuid
from datetime import date

from .gateway import NoAnswer


def pay_roasters(book, gateway, today=None):
    today = today or date.today()
    paid = []
    for roaster in book.roasters:
        cents = roaster["owed_cents"]
        if cents <= 0:
            continue
        answer = _transfer(gateway, roaster, cents, today)
        roaster["owed_cents"] = 0
        book.record(
            id=answer["id"], kind="payout", who=roaster["id"], cents=cents, on=today.isoformat()
        )
        paid.append((roaster["name"], cents))
    return paid


def _transfer(gateway, roaster, cents, today):
    pauses = iter((0.2, 0.5, 1.0))
    while True:
        request = _transfer_request(roaster, cents, today)
        try:
            return gateway.post("/transfers", **request)
        except NoAnswer:
            pause = next(pauses, None)
            if pause is None:
                raise
            time.sleep(pause)


def _transfer_request(roaster, cents, today):
    body = {
        "account": roaster["account"],
        "cents": cents,
        "memo": f"coffee, week {today.isocalendar().week}",
    }
    return {"body": body, "key": f"payout-{uuid.uuid4().hex}"}
