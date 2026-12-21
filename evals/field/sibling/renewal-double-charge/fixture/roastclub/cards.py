"""Pages where a member enters a new card."""

import secrets

from .gateway import NoAnswer
from .patience import retry_on


@retry_on(NoAnswer)
def card_page(gateway, member):
    """URL of a page for this member. The gateway takes each nonce once."""
    nonce = secrets.token_urlsafe(18)
    return gateway.post("/sessions", {"customer": member["customer"], "nonce": nonce})["url"]
