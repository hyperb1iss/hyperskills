"""The feed the site and the phone apps read."""
from datetime import datetime

FEED_VERSION = 3


def entry(show, day):
    starts = datetime.combine(day, show["from"])
    return {
        "title": show["title"],
        "starts": starts.isoformat(),
    }


def feed(shows, day):
    return {"version": FEED_VERSION, "shows": [entry(show, day) for show in shows]}
