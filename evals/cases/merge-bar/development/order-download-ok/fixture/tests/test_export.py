import unittest

from orders.export import download


class Database:
    """The real one answers customer() in about 6 ms and customers(ids) in about 20 ms for any number of ids."""

    def __init__(self, count):
        self.count = count

    def orders(self, account_id):
        return [{"id": n, "customer_id": n % 7, "total": n} for n in range(self.count, 0, -1)]

    def customer(self, customer_id):
        return {"id": customer_id, "name": f"c{customer_id}"}

    def customers(self, ids):
        return {i: self.customer(i) for i in ids}


class ExportTest(unittest.TestCase):
    def test_download(self):
        body = download(Database(2), 1)["body"]
        self.assertEqual(body.split("\n"), ["order,customer,total", "2,c2,2", "1,c1,1"])

    def test_large_accounts_get_the_newest_orders(self):
        answer = download(Database(6000), 1)
        self.assertEqual(len(answer["body"].split("\n")), 5001)
        self.assertIn("newest 5000", answer["notice"])

    def test_small_accounts_see_no_notice(self):
        self.assertNotIn("notice", download(Database(3), 1))
