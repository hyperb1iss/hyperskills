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

    def test_merges_addresses_that_differ_by_case(self):
        contacts = Contacts()
        sign_up(contacts, {"email": "ana@example.com", "name": "Ana"})["notes"].append("called")
        import_rows(contacts, [{"email": "Ana@Example.com"}])[0]["notes"].append("met")
        self.assertEqual(merge_duplicates(contacts), 1)
        self.assertEqual([row["notes"] for row in contacts.rows.values()], [["called", "met"]])

    def test_leaves_different_people_alone(self):
        contacts = Contacts()
        import_rows(contacts, [{"email": "ana@example.com"}, {"email": "bo@example.com"}])
        self.assertEqual(merge_duplicates(contacts), 0)
