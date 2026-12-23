import unittest

from contacts.entry import import_rows, sign_up
from contacts.merge import merge_duplicates
from contacts.store import Contacts


class ContactsTest(unittest.TestCase):
    def test_the_same_address_keeps_one_row(self):
        contacts = Contacts()
        sign_up(contacts, {"email": "ana@example.com", "name": "Ana"})
        import_rows(contacts, [{"email": "ana@example.com"}])
        self.assertEqual(len(contacts.rows), 1)

    def test_case_does_not_make_a_second_row(self):
        contacts = Contacts()
        sign_up(contacts, {"email": "ana@example.com", "name": "Ana"})
        import_rows(contacts, [{"email": "Ana@Example.com"}])
        self.assertEqual(len(contacts.rows), 1)

    def test_merges_rows_saved_before(self):
        contacts = Contacts()
        for number, email in enumerate(["ana@example.com", "Ana@Example.com"], 1):
            contacts.rows[number] = {"id": number, "email": email, "name": "", "notes": [str(number)]}
        self.assertEqual(merge_duplicates(contacts), 1)
        self.assertEqual(contacts.rows[1]["notes"], ["1", "2"])
