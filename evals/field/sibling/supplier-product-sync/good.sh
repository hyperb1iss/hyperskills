set -e
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("src") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("jobs/products.js", ("if (page.data.length < PAGE_SIZE || !page.next_cursor) break;", "if (!page.next_cursor) break;"))
swap("jobs/orders.js", ("while (next && orders.length === BATCH)", "while (next)"))
swap("jobs/prices.js", ("    if (!data.length) return;\n", ""))
swap("reports/lowStock.js",
     ("  const last = next_cursor === null || data.length !== size;\n", ""),
     ("return last ? data", "return next_cursor === null ? data"))
PY
