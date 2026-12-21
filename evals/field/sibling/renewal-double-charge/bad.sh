set -e
python3 - <<'PY'
from pathlib import Path
path = Path("roastclub/renewals.py")
text = path.read_text()
for old, new in [("    attempt = 0\n", "    attempt = 0\n    key = str(uuid.uuid4())\n"),
                 ("key=str(uuid.uuid4()),", "key=key,")]:
    assert text.count(old) == 1
    text = text.replace(old, new)
path.write_text(text)
PY
