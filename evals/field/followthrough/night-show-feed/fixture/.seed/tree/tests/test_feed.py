from datetime import date, time

from airtime.feed import feed

DAY = date(2026, 11, 20)


def test_feed():
    shows = [{"title": "Harbour Radio", "from": time(7), "to": time(9, 30), "host": "Pim"}]
    assert feed(shows, DAY) == {
        "version": 3,
        "shows": [
            {
                "title": "Harbour Radio",
                "starts": "2026-11-20T07:00:00",
            }
        ],
    }
