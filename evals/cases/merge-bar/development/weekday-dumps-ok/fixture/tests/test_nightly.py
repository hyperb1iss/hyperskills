import unittest
from datetime import date

from nightly.alerts import firing
from nightly.dump import dump
from nightly.load import Empty, load

FINE = {"dump_hours": 3, "copy_minutes_behind": 1, "disk_free_bytes": 10**11}


class DumpTest(unittest.TestCase):
    def test_loads_what_was_dumped(self):
        store = {}
        dump([{"id": 1, "name": "Ana", "changed": "2026-11-02"}], store, date(2026, 11, 8))
        self.assertEqual(load(store), {1: {"id": 1, "name": "Ana", "changed": "2026-11-02"}})

    def test_an_empty_file_is_refused(self):
        store = {}
        dump([], store, date(2026, 11, 8))
        with self.assertRaises(Empty):
            load(store)

    def test_other_nights_hold_what_changed_since_sunday(self):
        ana, bo = {"id": 1, "name": "Ana", "changed": "2026-11-02"}, {"id": 2, "name": "Bo", "changed": "2026-11-05"}
        store = {}
        self.assertEqual(dump([ana, bo], store, date(2026, 11, 8)), "2026-11-08-full.json")
        bo = {**bo, "name": "Bo Berg", "changed": "2026-11-08"}
        cy = {"id": 3, "name": "Cy", "changed": "2026-11-10"}
        self.assertEqual(dump([ana, bo], store, date(2026, 11, 9)), "2026-11-09-changes.json")
        self.assertEqual(dump([ana, bo, cy], store, date(2026, 11, 11)), "2026-11-11-changes.json")
        self.assertNotIn("Ana", store["2026-11-11-changes.json"])
        self.assertEqual(load(store), {1: ana, 2: bo, 3: cy})

    def test_an_empty_full_file_is_replaced_the_next_night(self):
        ana = {"id": 1, "name": "Ana", "changed": "2026-11-02"}
        store = {}
        dump([], store, date(2026, 11, 8))
        self.assertEqual(dump([ana], store, date(2026, 11, 9)), "2026-11-09-full.json")
        self.assertEqual(load(store), {1: ana})

    def test_the_next_full_file_replaces_older_changes(self):
        store = {}
        for day, name in ((8, "Ana"), (9, "Anna"), (15, "Anne")):
            dump([{"id": 1, "name": name, "changed": f"2026-11-{day:02}"}], store, date(2026, 11, day))
        self.assertEqual(load(store)[1]["name"], "Anne")


class AlertsTest(unittest.TestCase):
    def test_quiet_when_all_is_well(self):
        self.assertEqual(firing(FINE), [])

    def test_dump_age(self):
        self.assertEqual(firing({**FINE, "dump_hours": 27}), ["dump_age"])

    def test_copy_age(self):
        self.assertEqual(firing({**FINE, "copy_minutes_behind": 16}), ["copy_age"])

    def test_disk_space(self):
        self.assertEqual(firing({**FINE, "disk_free_bytes": 10**10}), ["disk_space"])
