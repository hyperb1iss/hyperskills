"""Rooms that need their coil defrosted."""

import struct

COIL = struct.Struct(">4xH8x")


def icing(site):
    """(room, coil temperature) where the coil is as cold as the room's limit or colder."""
    found = []
    for room, report in site.latest():
        (tenths,) = COIL.unpack(report.payload)
        if tenths / 10 <= room.ices_at:
            found.append((room, tenths / 10))
    return found
