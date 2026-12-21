"""The weekly payout run. Amounts are cents."""
from dataclasses import dataclass, field

FEE_PERCENT = 2


@dataclass
class Seller:
    name: str
    balance: int
    closed: bool = False  # account closed, balance still owed


@dataclass
class Run:
    payouts: dict = field(default_factory=dict)


def fee(amount):
    return amount * FEE_PERCENT // 100


def build(sellers):
    run = Run()
    for seller in sellers:
        net = seller.balance - fee(seller.balance)
        if net <= 0:
            continue
        run.payouts[seller.name] = net
    return run
