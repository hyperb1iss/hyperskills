"""Talk to a label printer."""
import socket

PORT = 9100


def send(printer, file):
    """Print the label in a file. Returns when the label is out."""
    with socket.create_connection((printer, PORT), timeout=10) as connection:
        connection.sendall(file.read_bytes())
        if connection.makefile("rb").readline().strip() != b"DONE":
            raise OSError(f"{printer} did not print the label")
