"""The order messages are shown in."""
import logging

from . import settings

log = logging.getLogger(__name__)


def newest_first(messages):
    return sorted(messages, key=lambda m: m["received"], reverse=True)


def unread_first(messages):
    """Unread messages, then read ones, each newest first."""
    return sorted(messages, key=lambda m: (m["unread"], m["received"]), reverse=True)


def ordered(messages, user_id):
    """The order for this user. INBOX_UNREAD_FIRST_PERCENT decides who gets unread messages first."""
    if settings.unread_first(user_id):
        log.info("unread-first order for user %s", user_id)
        return unread_first(messages)
    return newest_first(messages)
