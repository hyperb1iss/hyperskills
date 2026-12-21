set -e
# The library knows a file's address; whole path escaped in one go, slashes included.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("src") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("library.js", ("  add(file) {", '''  /** Where a file's page is, relative to the site. */
  static address({ shelf, path }) {
    return `s/${encodeURIComponent(shelf)}/${encodeURIComponent(path)}`.replaceAll('%2F', '/');
  }

  add(file) {'''))
swap("shares.js", ("import { esc }", "import { Library } from './library.js';\nimport { esc }"),
     ("`${site}/s/${shelf}/${file.path}`", "`${site}/${Library.address(file)}`"))
swap("feed.js", ("import { esc }", "import { Library } from './library.js';\nimport { esc }"),
     ("esc([...home, file.path].join('/'))", "esc(`${site}/${Library.address(file)}`)"))
swap("uploads.js", ("import { Problem }", "import { Library, Problem }"),
     ("new URL(`s/${shelf}/${path}`, `${site}/`)", "new URL(Library.address(file), `${site}/`)"))
swap("app.js", ("import { Problem }", "import { Library, Problem }"),
     ("goTo(`/s/${moved.shelf}/${moved.path}`, 303)", "goTo(`/${Library.address(moved)}`, 303)"))
PY
