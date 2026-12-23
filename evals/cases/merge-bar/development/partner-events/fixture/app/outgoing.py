"""Events waiting to go to partners."""
import json
import uuid

WAITS = [60, 540, 3000, 7200, 14400, 28800, 32400]  # seconds between tries, a day in all


class Outgoing:
    """Events in the `outgoing` table. post(url, event) sends one."""

    def __init__(self, db, clock, post):
        self.db, self.clock, self.post = db, clock, post

    def add(self, url, event):
        """Save an event as part of the caller's transaction. Its id lets the partner recognize a repeat."""
        body = json.dumps({"id": str(uuid.uuid4()), **event})
        self.db.execute("insert into outgoing (url, body, due) values (?, ?, ?)", (url, body, self.clock()))

    def send_due(self):
        """Send every event that is due. One that fails waits longer after each try and is marked failed after the last."""
        due = self.db.execute(
            "select id, url, body, tries from outgoing where state = 'waiting' and due <= ? order by id", (self.clock(),)
        ).fetchall()
        for row, url, body, tries in due:
            try:
                self.post(url, json.loads(body))
            except Exception as error:
                self.put_back(row, tries, error)
            else:
                with self.db:
                    self.db.execute("delete from outgoing where id = ?", (row,))

    def put_back(self, row, tries, error):
        with self.db:
            if tries < len(WAITS):
                self.db.execute("update outgoing set tries = ?, due = ? where id = ?", (tries + 1, self.clock() + WAITS[tries], row))
            else:
                self.db.execute("update outgoing set state = 'failed', error = ? where id = ?", (str(error), row))
