set -e
python3 - <<'PY'
from pathlib import Path
path = Path("src/refresh.js")
text = path.read_text()
old = "    const { items } = await getJson(show.feed);\n"
assert text.count(old) == 1
path.write_text(text.replace(old, '''    let items;
    try {
      ({ items } = await getJson(show.feed));
    } catch (error) {
      log(`refresh: skipped ${show.id}, ${error.message}`);
      continue;
    }
'''))
PY
