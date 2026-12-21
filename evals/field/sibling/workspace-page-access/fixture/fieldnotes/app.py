import json
from urllib.parse import parse_qsl, urlsplit

from . import handlers  # noqa: F401  (registers the routes)
from .routing import ROUTES, Context, HTTPError, NotFound, Unauthorized


class App:
    def __init__(self, db):
        self.db = db

    def handle(self, method, target, token=None, body=None):
        """Answer one request with (status, JSON-serialisable body)."""
        url = urlsplit(target)
        try:
            for verb, regex, signed_in, handler in ROUTES:
                match = regex.match(url.path)
                if verb != method or not match:
                    continue
                user_id = self._user(token)
                if signed_in and user_id is None:
                    raise Unauthorized("sign in first")
                ctx = Context(self.db, user_id, dict(parse_qsl(url.query)), body or {})
                return handler(ctx, **match.groupdict())
            raise NotFound("not found")
        except HTTPError as err:
            return err.status, {"error": str(err)}

    def _user(self, token):
        row = self.db.execute(
            "SELECT user_id FROM sessions WHERE token = ?", (token,)
        ).fetchone()
        return row["user_id"] if row else None

    def __call__(self, environ, start_response):
        length = int(environ.get("CONTENT_LENGTH") or 0)
        body = json.loads(environ["wsgi.input"].read(length)) if length else None
        token = environ.get("HTTP_AUTHORIZATION", "").removeprefix("Bearer ") or None
        target = environ["PATH_INFO"] + "?" + environ.get("QUERY_STRING", "")
        status, payload = self.handle(environ["REQUEST_METHOD"], target, token, body)
        start_response(f"{status} -", [("Content-Type", "application/json")])
        return [json.dumps(payload).encode()]
