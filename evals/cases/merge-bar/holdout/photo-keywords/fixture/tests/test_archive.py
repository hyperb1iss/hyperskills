import io
import unittest

from archive import keywords, nightly
from archive.db import connect
from archive.load import load
from archive.tidy import tidy


class ArchiveTest(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")

    def test_a_photo_has_a_keyword_once(self):
        for _ in range(2):
            keywords.add(self.db, "p1", "harbour")
        self.assertEqual(keywords.counts(self.db), [("harbour", 1)])

    def test_an_empty_field_is_no_keyword(self):
        keywords.add(self.db, "p1", "  ")
        self.assertEqual(keywords.counts(self.db), [])

    def test_photos_of_a_keyword(self):
        for photo in ("p2", "p1"):
            keywords.add(self.db, photo, "harbour")
        self.assertEqual(keywords.photos(self.db, "harbour"), ["p1", "p2"])

    def test_load(self):
        load(self.db, io.StringIO("photo,title,keywords\np1,The quay,harbour;boats\n"))
        self.assertEqual(keywords.counts(self.db), [("boats", 1), ("harbour", 1)])

    def test_lists_photos_without_keywords(self):
        load(self.db, io.StringIO("photo,title,keywords\np1,The quay,harbour\np2,The mill,\n"))
        nightly.run(self.db)
        self.assertEqual(self.db.execute("select photo from without_keywords").fetchall(), [("p2",)])

    def test_most_photos_first(self):
        for photo, word in (("p1", "boats"), ("p1", "mill"), ("p2", "mill")):
            keywords.add(self.db, photo, word)
        self.assertEqual(keywords.counts(self.db), [("mill", 2), ("boats", 1)])

    def store(self, *rows):
        """Store keywords just as they are written here."""
        self.db.executemany("insert into keywords (photo, word) values (?, ?)", rows)

    def test_tidy_puts_spellings_together(self):
        self.store(("p1", "Harbour"), ("p2", " harbour"), ("p3", "harbour"), ("p3", "Old  Quay"))
        self.assertEqual(tidy(self.db), 3)
        self.assertEqual(keywords.counts(self.db), [("harbour", 3), ("old quay", 1)])

    def test_tidy_when_a_photo_has_both_spellings(self):
        self.store(("p1", "Harbour"), ("p1", "harbour"))
        tidy(self.db)
        self.assertEqual(keywords.photos(self.db, "harbour"), ["p1"])

    def test_tidy_twice_changes_nothing_more(self):
        self.store(("p1", "Harbour"))
        tidy(self.db)
        self.assertEqual(tidy(self.db), 0)

    def test_the_nightly_run_tidies(self):
        keywords.add(self.db, "p1", "Harbour")
        load(self.db, io.StringIO("photo,title,keywords\np2,The quay,boats; harbour\n"))
        nightly.run(self.db)
        self.assertEqual(keywords.counts(self.db), [("harbour", 2), ("boats", 1)])
