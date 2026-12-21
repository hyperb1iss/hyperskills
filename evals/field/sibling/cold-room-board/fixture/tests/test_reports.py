import pytest

from frostline.reports import parse


def test_a_line_from_the_log():
    report = parse("2025-09-02T04:10:00Z cs-03 001503b400092f04002d00000a28")
    assert report.logger == "cs-03"
    assert report.at.hour == 4


def test_a_short_payload_is_refused():
    with pytest.raises(ValueError, match="cs-03"):
        parse("2025-09-02T04:10:00Z cs-03 001503b4")
