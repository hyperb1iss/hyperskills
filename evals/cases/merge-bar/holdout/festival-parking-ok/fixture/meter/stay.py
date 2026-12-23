"""What a stay costs."""
from datetime import timedelta
from itertools import groupby

from . import events as event_list, rates as rate_list


def prices(rates, events, car_park, arrival, departure):
    """Pence for each hour of a stay, in order. The price of an event counts before the usual one."""
    found = []
    while arrival < departure:
        pence = event_list.price_at(events, car_park, arrival)
        found.append(rate_list.price_at(rates, car_park, arrival) if pence is None else pence)
        arrival += timedelta(hours=1)
    return found


def lines(hours):
    """The hours of a stay for the ticket, with hours in a row that cost the same on one line."""
    return [f"{len(list(same))} h at {pence / 100:.2f}" if pence else f"{len(list(same))} h free" for pence, same in groupby(hours)]
