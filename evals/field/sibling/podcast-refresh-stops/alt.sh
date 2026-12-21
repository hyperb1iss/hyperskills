set -e
# One helper that works through a list and reports what failed; the run still ends with an error code.
cat > src/each.js <<'JS'
/** Run `work` for every entry. An entry that fails is logged, and the others go on. */
export async function each(entries, name, log, work) {
  let done = 0;
  for (const entry of entries) {
    try {
      await work(entry);
      done += 1;
    } catch (error) {
      log(`${name(entry)}: ${error.message}`);
      process.exitCode = 1;
    }
  }
  return done;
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

use = "import { each } from './each.js';\n"
byId = "({ id }) => id, log, "
swap("refresh.js", ("import { getJson }", use + "import { getJson }"),
     ("  for (const show of store.shows) {\n", f"  await each(store.shows, {byId}async (show) => {{\n"),
     ("      added += 1;\n    }\n  }\n", "      added += 1;\n    }\n  });\n"))
swap("covers.js", ("import { getBytes }", use + "import { getBytes }"),
     ('''  const images = await Promise.all(store.shows.map(({ cover }) => getBytes(cover)));
  for (const [index, { id }] of store.shows.entries()) {
    await store.saveCover(id, images[index]);
  }
  log(`covers: ${images.length} fetched`);
''', f'''  const fetched = await each(store.shows, {byId}async ({{ id, cover }}) => {{
    await store.saveCover(id, await getBytes(cover));
  }});
  log(`covers: ${{fetched}} fetched`);
'''))
swap("plays.js", ("import { getJson }", use + "import { getJson }"),
     ('''  for await (const [show, total] of totals(store.shows)) {
    gained += total - show.plays;
    show.plays = total;
  }
''', f'''  await each(store.shows, {byId}async (show) => {{
    const {{ total }} = await getJson(show.stats);
    gained += total - show.plays;
    show.plays = total;
  }});
'''), ('''
async function* totals(shows) {
  for (const show of shows) {
    const { total } = await getJson(show.stats);
    yield [show, total];
  }
}
''', ""))
swap("digest.js", ("import { sendJson }", use + "import { sendJson }"),
     ('''  await waiting.reduce(async (previous, subscriber) => {
    await previous;
''', "  const sent = await each(waiting, ({ email }) => email, log, async (subscriber) => {\n"),
     ("  }, Promise.resolve());\n  log(`digest: ${waiting.length} mails`);\n", "  });\n  log(`digest: ${sent} mails`);\n"))
PY
