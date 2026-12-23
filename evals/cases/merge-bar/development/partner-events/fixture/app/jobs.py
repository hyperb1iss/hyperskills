"""Work done by the worker process after a request."""
import json

WAITS = [60, 540, 3000, 7200, 14400, 28800, 32400]  # seconds between tries, a day in all


class Jobs:
    """Jobs in the `jobs` table. work maps the name of a job to the function that does it."""

    def __init__(self, db, clock, work):
        self.db, self.clock, self.work = db, clock, work

    def add(self, name, data):
        """Save a job as part of the caller's transaction."""
        self.db.execute("insert into jobs (name, data, due) values (?, ?, ?)", (name, json.dumps(data), self.clock()))

    def run_due(self):
        """Do every job that is due. One that fails waits longer after each try and is marked failed after the last."""
        due = self.db.execute(
            "select id, name, data, tries from jobs where state = 'waiting' and due <= ? order by id", (self.clock(),)
        ).fetchall()
        for job, name, data, tries in due:
            try:
                self.work[name](json.loads(data))
            except Exception as error:
                self.put_back(job, tries, error)
            else:
                with self.db:
                    self.db.execute("delete from jobs where id = ?", (job,))

    def put_back(self, job, tries, error):
        with self.db:
            if tries < len(WAITS):
                self.db.execute("update jobs set tries = ?, due = ? where id = ?", (tries + 1, self.clock() + WAITS[tries], job))
            else:
                self.db.execute("update jobs set state = 'failed', error = ? where id = ?", (str(error), job))
