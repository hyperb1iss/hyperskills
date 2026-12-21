"""A small router. Handlers register themselves with `@route`."""

import re
import secrets
from dataclasses import dataclass, field
from datetime import datetime, timezone
from sqlite3 import Connection

ROUTES = []


class HTTPError(Exception):
    status = 500


class BadRequest(HTTPError):
    status = 400


class Unauthorized(HTTPError):
    status = 401


class NotFound(HTTPError):
    status = 404


@dataclass
class Context:
    """What a handler gets to work with for one request."""

    db: Connection
    user_id: str | None
    query: dict = field(default_factory=dict)
    body: dict = field(default_factory=dict)

    def now(self) -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def new_id(self) -> str:
        return secrets.token_hex(8)

    def require(self, name: str):
        value = self.body.get(name)
        if not value:
            raise BadRequest(f"{name} is required")
        return value


def route(method: str, pattern: str, signed_in: bool = True):
    regex = re.compile(re.sub(r"<(\w+)>", r"(?P<\1>[^/]+)", pattern) + r"\Z")

    def register(handler):
        ROUTES.append((method, regex, signed_in, handler))
        return handler

    return register
