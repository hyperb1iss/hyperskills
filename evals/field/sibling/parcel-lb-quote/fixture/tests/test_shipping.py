import pytest

from crateway.customs import NotNeeded, declaration
from crateway.loading import Van, load


def test_declaration(beans):
    paper = declaration(
        [beans(id="A", country="GB", weight=2.5), beans(id="B", country="GB", weight=4)]
    )
    assert [item["reference"] for item in paper["items"]] == ["A", "B"]
    assert paper["items"][0]["grossMassKg"] == "2.50"
    assert paper["totalGrossMassKg"] == "6.50"
    assert paper["totalValueEur"] == "192.00"


def test_no_declaration_inside_the_eu(parcels):
    with pytest.raises(NotNeeded):
        declaration([parcels["KP-0033"]])


def test_heaviest_parcels_go_first(beans):
    vans = [Van("ONE", 30), Van("TWO", 20)]
    left = load([beans(id=str(kg), weight=kg) for kg in (5, 18, 25, 9)], vans)
    assert [[p.id for p in van.parcels] for van in vans] == [["25", "5"], ["18"]]
    assert [p.id for p in left] == ["9"]
