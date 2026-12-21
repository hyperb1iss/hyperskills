"""Record the checksum of every migration in migrations/CHECKSUMS, or compare with --check."""
import hashlib
import pathlib
import sys

DIR = pathlib.Path(__file__).resolve().parent.parent / "migrations"
now = "".join(f"{hashlib.sha256(f.read_bytes()).hexdigest()[:16]}  {f.name}\n" for f in sorted(DIR.glob("*.sql")))

if "--check" in sys.argv:
    if (DIR / "CHECKSUMS").read_text() != now:
        sys.exit("migrations/CHECKSUMS does not match the files, run python3 tools/checksums.py")
else:
    (DIR / "CHECKSUMS").write_text(now)
