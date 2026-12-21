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

swap("remove.js", ("message: Number(report.message)", "message: report.message"))
swap("mute.js", ("{ member: Number.parseInt(member, 10), hours", "{ member, hours"))
swap("collect.js", ("  state.newest = Math.max(state.newest, ...flags.map(({ message }) => message));\n",
                    "  // Oldest first, so the last one is the newest. Ids don't fit a number.\n"
                    "  state.newest = flags.at(-1)?.message ?? state.newest;\n"))
swap("record.js", ("+member === +id", "member === id"))
PY
