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

swap("watering.js", ("minutes || defaults.minutes", "minutes ?? defaults.minutes"),
     ("    .sort(", "    .filter(({ minutes }) => minutes > 0)\n    .sort("))
swap("feeding.js", ("bay.feed ? bay.feed : defaults.feed", "bay.feed ?? defaults.feed"))
swap("heating.js", ("  if (!heatBelow) return defaults.heatBelow;\n  return heatBelow;\n",
                    "  return heatBelow ?? defaults.heatBelow;\n"))
swap("moisture.js", ("if (moisture && moisture < dryBelow)", "if (moisture !== null && moisture < dryBelow)"))
PY
