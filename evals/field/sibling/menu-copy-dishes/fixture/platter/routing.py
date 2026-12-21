import re

ROUTES = []


def route(method, pattern):
    """Register a handler; it gets the kitchen, the request body and the path's parts."""
    regex = re.compile(re.sub(r"<(\w+)>", r"(?P<\1>[^/]+)", pattern) + r"\Z")

    def register(handler):
        ROUTES.append((method, regex, handler))
        return handler

    return register
