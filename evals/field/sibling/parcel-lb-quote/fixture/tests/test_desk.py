from decimal import Decimal

import pytest

from crateway.booking import booking
from crateway.labels import label, slip
from crateway.parcels import BadParcel, read_parcels
from crateway.rates import TooHeavy, quote


def test_price_by_weight(beans):
    assert quote(beans(weight=9.9)) == Decimal("20.75")
    assert quote(beans(weight=10)) == Decimal("20.75")
    assert quote(beans(weight=10.1)) == Decimal("29.60")
    assert quote(beans(weight=10.1, country="NL")) == Decimal("16.80")


def test_price_by_size(parcels):
    assert parcels["VL-0871"].litres == 98
    assert quote(parcels["VL-0871"]) == Decimal("16.80")


def test_no_price_over_the_last_band(beans):
    with pytest.raises(TooHeavy):
        quote(beans(weight=30.5))


def test_label(parcels):
    assert label(parcels["KP-0033"]) == "HEDDA KERN\n20095  DE\n\nKP-0033  Kopje"
    assert label(parcels["VL-0872"]).endswith("*** LIFT WITH TWO ***")


def test_slip_says_what_the_shop_said(parcels):
    assert "  Cast iron cookware\n  30 lb\n" in slip(parcels["NG-2291"])
    assert "  Wheelset\n  4.2 kg\n" in slip(parcels["VL-0871"])


def test_booking_names_the_unit(parcels):
    assert booking(parcels["KP-0033"])["mass"] == {"value": 12, "unit": "kg"}
    assert booking(parcels["NG-2292"])["mass"] == {"value": 6.5, "unit": "lb"}


@pytest.mark.parametrize("weight, unit", [("0", "kg"), ("heavy", "kg"), ("3", "stone")])
def test_rows_that_make_no_sense(tmp_path, weight, unit):
    path = tmp_path / "parcels.csv"
    path.write_text(
        "id,shop,contents,weight,unit,length_cm,width_cm,height_cm,country,postcode,recipient,value_eur\n"
        f"X-1,X,Things,{weight},{unit},10,10,10,NL,1,Y,1\n"
    )
    with pytest.raises(BadParcel):
        read_parcels(path)
