"""Print the release notes gathered in changes/, or check that a pull request has its line."""
import pathlib
import sys

CHANGES = pathlib.Path(__file__).resolve().parent.parent / "changes"

if sys.argv[1:2] == ["--check"]:
    note = CHANGES / f"{sys.argv[2]}.md"
    if not note.is_file() or not note.read_text().strip():
        sys.exit(f"no release note, expected changes/{note.name}")
else:
    for note in sorted(CHANGES.glob("*.md"), key=lambda f: int(f.stem)):
        print(f"- {note.read_text().strip()} (#{note.stem})")
