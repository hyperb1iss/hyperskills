"""Send a request to the page that answers it."""
from dataclasses import dataclass


@dataclass
class Request:
    path: str
    user: str | None = None


@dataclass
class Response:
    status: int
    body: object = None


class Router:
    """Pages by path. A page answers only signed-in users unless it is registered as public."""

    def __init__(self):
        self.pages, self.public = {}, set()

    def page(self, path, public=False):
        """Register the function that answers a path."""
        def register(function):
            self.pages[path] = function
            if public:
                self.public.add(path)
            return function
        return register

    def handle(self, request):
        if request.path not in self.pages:
            return Response(404)
        if request.user is None and request.path not in self.public:
            return Response(401)
        return self.pages[request.path](request)
