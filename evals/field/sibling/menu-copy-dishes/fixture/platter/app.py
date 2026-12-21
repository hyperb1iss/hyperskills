import json
from urllib.parse import parse_qsl, urlsplit

from . import clients, menus, orders, quotes  # noqa: F401  (registers the routes)
from .kitchen import Problem
from .routing import ROUTES


class App:
    def __init__(self, kitchen):
        self.kitchen = kitchen

    def handle(self, method, target, body=None):
        """Answer one request with (status, JSON text)."""
        url = urlsplit(target)
        try:
            for verb, regex, handler in ROUTES:
                match = regex.match(url.path)
                if verb == method and match:
                    given = {**dict(parse_qsl(url.query)), **(body or {})}
                    answer = handler(self.kitchen, given, **match.groupdict())
                    if method != "GET":
                        self.kitchen.save()
                    return 200, json.dumps(answer)
            raise Problem(404, "not found")
        except Problem as err:
            return err.status, json.dumps({"error": str(err)})

    def __call__(self, environ, start_response):
        length = int(environ.get("CONTENT_LENGTH") or 0)
        body = json.loads(environ["wsgi.input"].read(length)) if length else None
        target = environ["PATH_INFO"] + "?" + environ.get("QUERY_STRING", "")
        status, text = self.handle(environ["REQUEST_METHOD"], target, body)
        start_response(f"{status} -", [("Content-Type", "application/json")])
        return [text.encode()]
