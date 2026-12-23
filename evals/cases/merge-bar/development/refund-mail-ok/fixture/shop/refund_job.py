"""The refund job. Support enters a refund as a positive number of cents; the form refuses anything else.

bank and mail only add to the outbox, which is saved in one transaction when send_refund returns.
"""

from .refunds import bank_line, refund_mail


def send_refund(bank_file, mail, order, cents):
    bank_file.write(bank_line(order, cents) + "\n")
    mail.send(order["email"], refund_mail(order, cents))
