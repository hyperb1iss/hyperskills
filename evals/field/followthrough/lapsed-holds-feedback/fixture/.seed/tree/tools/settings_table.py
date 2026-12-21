"""Write the table in docs/settings.md from larder/settings.py, or check it with --check."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from larder.settings import SETTINGS  # noqa: E402

DOC = ROOT / "docs" / "settings.md"


def render():
    rows = [f"| `{name}` | {default} | {text} |" for name, (default, text) in SETTINGS.items()]
    return "\n".join(["# Settings", "", "| Name | Default | What it does |", "| --- | --- | --- |", *rows, ""])


if "--check" in sys.argv:
    if DOC.read_text() != render():
        sys.exit("docs/settings.md does not match larder/settings.py, run python3 tools/settings_table.py")
else:
    DOC.write_text(render())
