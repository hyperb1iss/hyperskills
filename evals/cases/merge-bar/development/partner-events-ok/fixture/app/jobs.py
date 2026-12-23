"""Client for the host's job queue."""


class Jobs:
    """request(path, body) sends one request to the host."""

    def __init__(self, request):
        self.request = request

    def add(self, name, data):
        """Ask the host to call /jobs/<name> with this data. It makes 3 tries within 10 minutes, then drops the job."""
        self.request("enqueue", {"name": name, "data": data})
