from payouts.run import Seller, build


def test_pays_the_balance_less_the_fee():
    assert build([Seller("wool", 10000)]).payouts == {"wool": 9800}


def test_nothing_owed_nothing_paid():
    assert build([Seller("wool", 0)]).payouts == {}
