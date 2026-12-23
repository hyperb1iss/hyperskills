import unittest

from board import markup, mentions, page
from board.directory import Directory


def directory(away=()):
    """A directory that knows everyone; p7 is called "Person 007"."""
    def person(person_id):
        return {"name": f"Person {int(person_id[1:]):03}", "away": person_id in away}

    def request(path, body):
        return person(body) if path == "person" else {one: person(one) for one in body}

    return Directory(request)


def project(members):
    return {"id": 12, "title": "Harbour", "members": [f"p{n}" for n in range(members)], "tasks": ["Paint"]}


class PageTest(unittest.TestCase):
    def test_people_come_by_name(self):
        names = [person["name"] for person in page.collect(directory(), project(3))["people"]]
        self.assertEqual(names, ["Person 000", "Person 001", "Person 002"])

    def test_markup_marks_people_who_are_away(self):
        html = markup.people(page.collect(directory(away={"p0"}), project(1)))
        self.assertEqual(html, "<ul><li>Person 000 (away)</li></ul>")

    def test_mentions(self):
        self.assertEqual(mentions.with_names(directory(), "ask @p7"), "ask Person 007")

    def test_people_who_are_away_come_last(self):
        names = [person["name"] for person in page.collect(directory(away={"p0"}), project(3))["people"]]
        self.assertEqual(names, ["Person 001", "Person 002", "Person 000"])

    def test_a_team_at_the_limit_keeps_the_panel(self):
        self.assertEqual(len(page.collect(directory(), project(100))["people"]), 100)

    def test_a_larger_team_gets_a_link(self):
        html = markup.people(page.collect(directory(), project(101)))
        self.assertEqual(html, '<a href="/directory/projects/12">See everyone in the directory</a>')
