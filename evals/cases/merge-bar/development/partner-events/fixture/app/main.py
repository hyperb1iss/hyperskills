"""The parts of the app, put together. The web server calls place. The worker process calls tick every five seconds."""
import time

from . import orders, partners
from .db import connect
from .jobs import Jobs
from .outgoing import Outgoing


class App:
    def __init__(self, database, work, clock=time.time):
        self.db = connect(database)
        self.jobs = Jobs(self.db, clock, work)
        self.outgoing = Outgoing(self.db, clock, partners.post)

    def place(self, customer, total):
        return orders.place(self.db, self.jobs, self.outgoing, customer, total)

    def tick(self):
        self.jobs.run_due()
        self.outgoing.send_due()
