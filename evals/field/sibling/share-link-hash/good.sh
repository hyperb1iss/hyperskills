set -e
cat > src/links.js <<'JS'
/** Path of a file's page. Names may hold any character, so each step is escaped. */
export function filePath(shelfId, path) {
  return `/s/${shelfId}/${path.split('/').map(encodeURIComponent).join('/')}`;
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

swap("shares.js", ("import { esc }", "import { filePath } from './links.js';\nimport { esc }"),
     ("`${site}/s/${shelf}/${file.path}`", "`${site}${filePath(shelf, file.path)}`"))
swap("feed.js", ("import { esc }", "import { filePath } from './links.js';\nimport { esc }"),
     ("esc([...home, file.path].join('/'))", "esc(site + filePath(shelf.id, file.path))"))
swap("uploads.js", ("import { Problem } from './library.js';\n", "import { Problem } from './library.js';\nimport { filePath } from './links.js';\n"),
     ("    const { href } = new URL(`s/${shelf}/${path}`, `${site}/`);\n", ""),
     ("url: href });", "url: site + filePath(shelf, path) });"))
swap("app.js", ("import { esc, page }", "import { filePath } from './links.js';\nimport { esc, page }"),
     ("goTo(`/s/${moved.shelf}/${moved.path}`, 303)", "goTo(filePath(moved.shelf, moved.path), 303)"))
swap("pages.js", ("import { esc, page }", "import { filePath } from './links.js';\nimport { esc, page }"),
     ('''    .map(({ path }) => {
      const steps = path.split('/').map(encodeURIComponent);
      return `<li><a href="/s/${shelf.id}/${steps.join('/')}">${esc(path)}</a></li>`;
    });
''', '''    .map(({ path }) => `<li><a href="${filePath(shelf.id, path)}">${esc(path)}</a></li>`);
'''))
PY
