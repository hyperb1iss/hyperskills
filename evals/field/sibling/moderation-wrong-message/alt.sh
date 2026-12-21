set -e
# BigInt wherever an id is compared or passed on.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("src") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("remove.js", ("message: Number(report.message)", "message: BigInt(report.message)"))
swap("mute.js", ("Number.parseInt(member, 10)", "BigInt(member)"))
swap("commons.js", ("body && JSON.stringify(body)", "body && JSON.stringify(body, digits)"),
     ("export function createCommons(", "/** Ids go out as strings of digits. */\nconst digits = (key, value) => (typeof value === 'bigint' ? String(value) : value);\n\nexport function createCommons("))
swap("collect.js", ("  state.newest = Math.max(state.newest, ...flags.map(({ message }) => message));\n",
     '''  const newest = flags
    .map(({ message }) => BigInt(message))
    .reduce((highest, id) => (id > highest ? id : highest), BigInt(state.newest));
  state.newest = String(newest);
'''))
swap("record.js", ("+member === +id", "BigInt(member) === BigInt(id)"))
PY
