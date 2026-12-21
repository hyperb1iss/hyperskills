"""One reading as the scales send it: hive, count and temperature in tenths."""
import struct

FRAME = struct.Struct(">BIh")


def unpack(frame):
    hive, count, tenths = FRAME.unpack(frame)
    return {"hive": hive, "count": count, "celsius": tenths / 10}
