"""Write the list of files the dome computers install, or compare with --check."""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
now = "".join(f"{f.relative_to(ROOT)}\n" for f in sorted(ROOT.glob("domeslots/**/*.py")))

if "--check" in sys.argv:
    if (ROOT / "MANIFEST").read_text() != now:
        sys.exit("MANIFEST does not list the files in domeslots/, run python3 tools/manifest.py")
else:
    (ROOT / "MANIFEST").write_text(now)
