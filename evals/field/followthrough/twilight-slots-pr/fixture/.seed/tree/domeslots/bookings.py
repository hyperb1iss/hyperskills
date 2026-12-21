"""Who has which slot."""
from domeslots.slots import slots


class Taken(Exception):
    pass


class Dome:
    def __init__(self):
        self.booked = {}

    def free(self, night):
        return [slot for slot in slots(night) if slot not in self.booked]

    def book(self, slot, observer):
        if slot in self.booked:
            raise Taken(slot)
        self.booked[slot] = observer
