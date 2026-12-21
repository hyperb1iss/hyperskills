set -e
cat >> src/days.js <<'JS'

/** `count` months later: the same day of the month, or the last one if there is no such day. */
export function monthsAfter(day, count) {
  const later = new Date(Date.UTC(day.getUTCFullYear(), day.getUTCMonth() + count + 1, 0));
  later.setUTCDate(Math.min(day.getUTCDate(), later.getUTCDate()));
  return later;
}
JS
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("src") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("rent.js", ("import { written }", "import { monthsAfter, written }"),
     ("    const due = new Date(began);\n    due.setUTCMonth(due.getUTCMonth() + month);\n",
      "    const due = monthsAfter(new Date(began), month);\n"))
swap("notice.js", ("import { dayFrom, written }", "import { dayFrom, monthsAfter, written }"),
     ("  const from = dayFrom(given);\n  const end = Date.UTC(from.getUTCFullYear(), from.getUTCMonth() + NOTICE, from.getUTCDate());\n"
      "  tenancy.ended = written(new Date(end));\n",
      "  tenancy.ended = written(monthsAfter(dayFrom(given), NOTICE));\n"))
swap("deposit.js", ("import { written }", "import { monthsAfter, written }"),
     ('''  const [year, month, day] = ended.split('-').map(Number);
  // Months count from 0 here, so `month` is already the next one.
  return { backBy: written(new Date(Date.UTC(year, month, day))) };
''', "  return { backBy: written(monthsAfter(new Date(ended), 1)) };\n"))
swap("inspections.js", ("import { written }", "import { monthsAfter, written }"),
     ("nextVisit(boilerSeen)", "written(monthsAfter(new Date(boilerSeen), HALF_YEAR))"),
     ('''
function nextVisit(last) {
  const visit = new Date(last);
  const months = visit.getUTCFullYear() * 12 + visit.getUTCMonth() + HALF_YEAR;
  visit.setUTCFullYear(Math.floor(months / 12), months % 12);
  return written(visit);
}
''', ""))
PY
