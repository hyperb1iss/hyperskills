"""Settings, read from the environment."""
import os
import zlib


def page_size():
    return int(os.environ.get("INBOX_PAGE_SIZE", "50"))


def unread_first(user_id):
    """Whether this user is in the unread-first rollout. INBOX_UNREAD_FIRST_OFF=1 turns it off for everyone."""
    if os.environ.get("INBOX_UNREAD_FIRST_OFF") == "1":
        return False
    percent = int(os.environ.get("INBOX_UNREAD_FIRST_PERCENT", "0"))
    return zlib.crc32(str(user_id).encode()) % 100 < percent
