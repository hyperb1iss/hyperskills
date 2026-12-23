"""Send a request to the page that answers it."""
from dataclasses import dataclass


class NotSignedIn(Exception):
    """The page needs a signed-in user and the request has none."""


@dataclass
class Request:
    path: str
    user: str | None = None


@dataclass
class Response:
    status: int
    body: object = None


def require_user(request):
    """Return the signed-in user."""
    if request.user is None:
        raise NotSignedIn(request.path)
    return request.user


class Router:
    def __init__(self):
        self.pages = {}

    def page(self, path):
        """Register the function that answers a path."""
        def register(function):
            self.pages[path] = function
            return function
        return register

    def handle(self, request):
        if request.path not in self.pages:
            return Response(404)
        try:
            return self.pages[request.path](request)
        except NotSignedIn:
            return Response(401)
