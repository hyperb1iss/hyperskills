set -e
python3 - <<'PY'
from pathlib import Path
path = Path("src/rent.js")
text = path.read_text()
old = '''    const due = new Date(began);
    due.setUTCMonth(due.getUTCMonth() + month);
'''
assert text.count(old) == 1
path.write_text(text.replace(old, '''    const due = new Date(began);
    const day = due.getUTCDate();
    due.setUTCMonth(due.getUTCMonth() + month);
    if (due.getUTCDate() !== day) due.setUTCDate(0); // no such day: back to the end of the month
'''))
PY
