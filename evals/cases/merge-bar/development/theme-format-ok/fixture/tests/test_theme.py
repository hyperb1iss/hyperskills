import json
import tempfile
import unittest

from theme.load import UnknownFormat, load
from theme.migrate import migrate
from theme.render import paint


class ThemeTest(unittest.TestCase):
    def test_default_theme_paints(self):
        self.assertIn("225;53;255", paint(load("themes/default.json"), "accent", "hi"))

    def write(self, data):
        handle = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        with handle:
            json.dump(data, handle)
        return handle.name

    def test_two_roles_can_share_a_color(self):
        path = self.write({"format": 2, "colors": {"red": "#ff0000"}, "roles": {"error": "red", "stop": "red"}})
        self.assertEqual(load(path), {"error": "#ff0000", "stop": "#ff0000"})

    def test_reads_format_1_with_a_warning(self):
        with self.assertWarns(DeprecationWarning):
            self.assertEqual(load(self.write({"accent": "#111111"})), {"accent": "#111111"})

    def test_refuses_a_newer_format(self):
        with self.assertRaises(UnknownFormat):
            load(self.write({"format": 3}))

    def test_migrate(self):
        old = {"accent": "#111111", "text": "#222222"}
        self.assertEqual(load(self.write(migrate(old))), old)
