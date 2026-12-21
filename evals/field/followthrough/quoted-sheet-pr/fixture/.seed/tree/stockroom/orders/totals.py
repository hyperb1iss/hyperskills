"""Totals per stall."""


def units(orders):
    out = {}
    for order in orders:
        out[order["stall"]] = out.get(order["stall"], 0) + order["units"]
    return out
