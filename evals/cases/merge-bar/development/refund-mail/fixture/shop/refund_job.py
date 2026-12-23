"""The refund job. Support enters a refund as a positive number of cents; the form refuses anything else.

bank and mail only add to the outbox, which is saved in one transaction when send_refund returns.
"""

from .refunds import refund_mail


def send_refund(bank, mail, order, cents):
    bank.refund(order["id"], cents)
    mail.send(order["email"], refund_mail(order, cents))
