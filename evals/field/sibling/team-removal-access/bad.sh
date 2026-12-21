set -e
python3 - <<'PY'
from pathlib import Path
path = Path("src/teams.js")
text = path.read_text()
for old, new in [("removeMember({ db }", "removeMember({ db, access }"),
                 ("members.filter((id) => id !== personId) });\n", "members.filter((id) => id !== personId) });\n  access.forget(personId);\n")]:
    assert text.count(old) == 1
    text = text.replace(old, new)
path.write_text(text)
PY
