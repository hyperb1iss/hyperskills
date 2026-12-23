"""Client for the company directory."""


class Directory:
    """request(path, body) sends one request and returns the answer."""

    def __init__(self, request):
        self.request = request

    def person(self, person_id):
        """Return one person as {"name": ..., "away": ...}."""
        return self.request("person", person_id)

    def people(self, person_ids):
        """Return {id: person} for up to 1,000 ids."""
        return self.request("people", list(person_ids))
