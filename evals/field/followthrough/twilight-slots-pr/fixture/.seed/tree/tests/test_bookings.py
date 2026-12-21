from datetime import date

import pytest

from domeslots.bookings import Dome, Taken

NIGHT = date(2026, 10, 3)


def test_a_slot_goes_once():
    dome = Dome()
    slot = dome.free(NIGHT)[0]
    dome.book(slot, "Ines")
    assert slot not in dome.free(NIGHT)
    with pytest.raises(Taken):
        dome.book(slot, "Oke")
