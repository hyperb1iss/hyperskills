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
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("src") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("covers.js", ('''  const images = await Promise.all(store.shows.map(({ cover }) => getBytes(cover)));
  for (const [index, { id }] of store.shows.entries()) {
    await store.saveCover(id, images[index]);
  }
  log(`covers: ${images.length} fetched`);
''', '''  const images = await Promise.allSettled(store.shows.map(({ cover }) => getBytes(cover)));
  let fetched = 0;
  for (const [index, { id }] of store.shows.entries()) {
    const { status, value, reason } = images[index];
    if (status === 'rejected') {
      log(`covers: skipped ${id}, ${reason.message}`);
      continue;
    }
    await store.saveCover(id, value);
    fetched += 1;
  }
  log(`covers: ${fetched} fetched`);
'''))
swap("plays.js", ("totals(store.shows)", "totals(store.shows, log)"), ("function* totals(shows)", "function* totals(shows, log)"),
     ('''    const { total } = await getJson(show.stats);
    yield [show, total];
''', '''    let total;
    try {
      ({ total } = await getJson(show.stats));
    } catch (error) {
      log(`plays: skipped ${show.id}, ${error.message}`);
      continue;
    }
    yield [show, total];
'''))
swap("digest.js", ('''  await waiting.reduce(async (previous, subscriber) => {
    await previous;
    await sendJson('POST', mailUrl, { to: subscriber.email, subject: 'New this week', text });
    subscriber.mailed = today;
    await store.save();
  }, Promise.resolve());
  log(`digest: ${waiting.length} mails`);
''', '''  let sent = 0;
  for (const subscriber of waiting) {
    try {
      await sendJson('POST', mailUrl, { to: subscriber.email, subject: 'New this week', text });
    } catch (error) {
      log(`digest: could not mail ${subscriber.email}, ${error.message}`);
      continue;
    }
    subscriber.mailed = today;
    await store.save();
    sent += 1;
  }
  log(`digest: ${sent} mails`);
'''))
PY
