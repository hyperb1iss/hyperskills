import struct

from hive import report, wire


def test_line_for_the_mail():
    reading = wire.unpack(struct.pack(">BIh", 3, 12560, 200))
    assert report.line(reading) == "hive 3: 31.40 kg"
