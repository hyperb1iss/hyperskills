"""Where contacts are kept."""
import itertools


class Contacts:
    def __init__(self):
        self.rows, self._ids = {}, itertools.count(1)

    def find(self, email):
        email = email.lower()
        return next((row for row in self.rows.values() if row["email"] == email), None)

    def add(self, email, name):
        """Save a person and return their row; an address already saved keeps its row."""
        email = email.lower()
        found = self.find(email)
        if found:
            found["name"] = name or found["name"]
            return found
        row = {"id": next(self._ids), "email": email, "name": name, "notes": []}
        self.rows[row["id"]] = row
        return row

    def remove(self, contact_id):
        del self.rows[contact_id]
