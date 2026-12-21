"""Talking to an instrument."""

import socket

from .errors import InstrumentError


def tell(instrument, line) -> str:
    """Send one command and return what comes after OK."""
    host, port = instrument["address"].rsplit(":", 1)
    with socket.create_connection((host, int(port)), timeout=600) as connection:
        connection.sendall(f"{line}\n".encode())
        with connection.makefile(encoding="utf-8") as answers:
            answer = answers.readline().strip()
    verdict, _, rest = answer.partition(" ")
    if verdict != "OK":
        raise InstrumentError(f"{instrument['name']}: {rest or 'no answer'}")
    return rest
