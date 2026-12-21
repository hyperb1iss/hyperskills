from datetime import date

import pytest

from roastclub.book import month_after
from roastclub.cards import card_page
from roastclub.gateway import NoAnswer
from roastclub.renewals import renew
from roastclub.roasters import pay_roasters
from roastclub.support import Refused, refund, top_up


def test_renews_members_who_are_due(book, gateway):
    assert renew(book, gateway, date(2025, 6, 1)) == (["m-01"], [])
    assert book.member("m-01")["paid_until"] == "2025-07-01"
    assert gateway.requests == [
        ("/charges", {"customer": "cus_8101", "cents": 1850, "memo": "renewal from 2025-06-01"})
    ]
    assert renew(book, gateway, date(2025, 6, 1)) == ([], [])


def test_renewal_survives_a_dropped_connection(book, gateway):
    gateway.silent = 2
    assert renew(book, gateway, date(2025, 6, 1)) == (["m-01"], [])


def test_renewal_gives_up_in_the_end(book, gateway):
    gateway.silent = 50
    renewed, failed = renew(book, gateway, date(2025, 6, 1))
    assert renewed == [] and failed[0][0] == "m-01"
    assert book.member("m-01")["paid_until"] == "2025-06-01"


def test_end_of_month():
    assert month_after(date(2025, 1, 31)) == date(2025, 2, 28)
    assert month_after(date(2025, 12, 5)) == date(2026, 1, 5)


def test_two_refunds_of_the_same_size(book, gateway):
    first = refund(book, gateway, "ch_1027", 600, "one stale bag")
    second = refund(book, gateway, "ch_1027", 600, "one stale bag")
    assert first != second
    assert book.refunded("ch_1027") == 1200
    with pytest.raises(Refused):
        refund(book, gateway, "ch_1027", 1000)


def test_top_ups_add_up(book, gateway):
    assert top_up(book, gateway, "m-02", 1000) == 1500
    assert top_up(book, gateway, "m-02", 1000) == 2500
    assert [body["cents"] for _, body in gateway.requests] == [1000, 1000]


def test_roasters_are_paid_what_we_owe(book, gateway):
    assert pay_roasters(book, gateway) == [("Northbank Roasting", 41200)]
    assert pay_roasters(book, gateway) == []


def test_unpaid_roaster_stays_owed(book, gateway):
    gateway.silent = 50
    with pytest.raises(NoAnswer):
        pay_roasters(book, gateway)
    assert book.roasters[0]["owed_cents"] == 41200


def test_card_page_after_a_dropped_connection(book, gateway):
    gateway.silent = 1
    assert card_page(gateway, book.member("m-01")).startswith("https://pay.example/")
