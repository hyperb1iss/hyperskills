"""The parts of the app, put together. The web server calls place. The host calls tick once a minute."""
import time

from . import carts, orders, partners
from .db import connect
from .jobs import Jobs
from .outgoing import Outgoing


class App:
    def __init__(self, database, request, clock=time.time):
        self.db, self.clock = connect(database), clock
        self.jobs = Jobs(request)
        self.outgoing = Outgoing(self.db, clock, partners.post)

    def place(self, customer, total):
        return orders.place(self.db, self.jobs, self.outgoing, customer, total)

    def tick(self):
        carts.forget_old(self.db, self.clock())
        self.outgoing.send_due()
