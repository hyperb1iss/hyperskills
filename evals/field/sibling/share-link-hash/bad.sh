set -e
python3 - <<'PY'
from pathlib import Path
path = Path("src/shares.js")
text = path.read_text()
old = "/${file.path}`;"
assert text.count(old) == 1
path.write_text(text.replace(old, "/${file.path.split('/').map(encodeURIComponent).join('/')}`;"))
PY
