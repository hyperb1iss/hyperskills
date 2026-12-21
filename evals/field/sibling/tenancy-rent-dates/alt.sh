set -e
# Each place keeps its own arithmetic and steps back when it has run into the following month.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("src") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("rent.js", ("    due.setUTCMonth(due.getUTCMonth() + month);\n",
     "    due.setUTCMonth(due.getUTCMonth() + month);\n    if (due.getUTCDate() < Number(began.slice(8))) due.setUTCDate(0);\n"))
swap("notice.js", ('''  const end = Date.UTC(from.getUTCFullYear(), from.getUTCMonth() + NOTICE, from.getUTCDate());
  tenancy.ended = written(new Date(end));
''', '''  const end = new Date(from);
  end.setUTCMonth(from.getUTCMonth() + NOTICE);
  if (end.getUTCDate() !== from.getUTCDate()) end.setUTCDate(0);
  tenancy.ended = written(end);
'''))
swap("deposit.js", ("  return { backBy: written(new Date(Date.UTC(year, month, day))) };\n",
     '''  const lastOfNext = new Date(Date.UTC(year, month + 1, 0)).getUTCDate();
  return { backBy: written(new Date(Date.UTC(year, month, Math.min(day, lastOfNext)))) };
'''))
swap("inspections.js", ("  visit.setUTCFullYear(Math.floor(months / 12), months % 12);\n",
     "  const lastDay = new Date(Date.UTC(0, 0, 0)).setUTCFullYear(Math.floor(months / 12), (months % 12) + 1, 0);\n"
     "  const day = Math.min(visit.getUTCDate(), new Date(lastDay).getUTCDate());\n"
     "  visit.setUTCFullYear(Math.floor(months / 12), months % 12, day);\n"))
PY
