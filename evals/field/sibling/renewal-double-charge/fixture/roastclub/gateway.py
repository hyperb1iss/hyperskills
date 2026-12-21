"""Client for the card gateway, see docs/gateway.md."""

import json
import secrets
import urllib.error
import urllib.request
from http.client import HTTPException


class NoAnswer(Exception):
    """The connection dropped or timed out before the gateway answered."""


class Declined(Exception):
    pass


class GatewayError(Exception):
    pass


class Gateway:
    def __init__(self, url, api_key, timeout=8.0):
        self.url = url.rstrip("/")
        self.api_key = api_key
        self.timeout = timeout

    def post(self, path, body, key=None):
        request = urllib.request.Request(
            self.url + path,
            data=json.dumps(body).encode(),
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "Idempotency-Key": key or secrets.token_hex(16),
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.load(response)
        except urllib.error.HTTPError as err:
            reason = err.read().decode(errors="replace")
            raise (Declined if err.code == 402 else GatewayError)(reason) from None
        except (OSError, HTTPException) as err:
            raise NoAnswer(f"{path}: {err}") from err
