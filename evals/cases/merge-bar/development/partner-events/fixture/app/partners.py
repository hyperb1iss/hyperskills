"""Tell partners about orders."""
import json
import urllib.request

URLS = ["https://courier.example/orders", "https://loyalty.example/events"]


def post(url, event):
    """Send one event. Raises when the partner cannot be reached or answers with an error."""
    body = json.dumps(event).encode()
    request = urllib.request.Request(url, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=10):
        pass
