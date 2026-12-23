import contextlib
import io
import pathlib
import tempfile
import unittest

from drafts.__main__ import main
from drafts.draft import Draft
from drafts.files import load, save

EXAMPLE = pathlib.Path(__file__).parent.parent / "examples" / "twill.json"
FORMAT_1 = '{"format": 1, "name": "Twill", "threading": "12341234", "tie_up": ["12", "23", "34", "14"], "treadling": "1234"}\n'
TWILL = Draft("Twill", [1, 2, 3, 4, 1, 2, 3, 4], [[1, 2], [2, 3], [3, 4], [1, 4]], [1, 2, 3, 4])


class FilesTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.file = pathlib.Path(folder.name) / "draft.json"

    def test_a_saved_draft_opens_again(self):
        save(TWILL, self.file)
        self.assertEqual(load(self.file), TWILL)

    def test_a_newer_file_is_refused(self):
        self.file.write_text('{"format": 9}')
        with self.assertRaisesRegex(ValueError, "newer version"):
            load(self.file)

    def test_the_example_opens(self):
        self.assertEqual(load(EXAMPLE), TWILL)

    def test_show_prints_the_cloth(self):
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            main(["show", str(EXAMPLE)])
        self.assertEqual(printed.getvalue().split(), ["##..##..", ".##..##.", "..##..##", "#..##..#"])

    def test_twelve_shafts(self):
        wide = Draft("Wide", [1, 11, 12], [[1, 12], [11]], [2, 1])
        save(wide, self.file)
        self.assertEqual(load(self.file), wide)

    def test_format_1_opens(self):
        self.file.write_text(FORMAT_1)
        self.assertEqual(load(self.file), TWILL)

    def test_convert_to_format_1(self):
        main(["convert", str(EXAMPLE), str(self.file), "--format", "1"])
        self.assertEqual(self.file.read_text(), FORMAT_1)

    def test_format_1_has_no_twelfth_shaft(self):
        with self.assertRaisesRegex(ValueError, "above 9"):
            save(Draft("Wide", [1, 12], [[1], [12]], [1, 2]), self.file, 1)
        self.assertFalse(self.file.exists())
