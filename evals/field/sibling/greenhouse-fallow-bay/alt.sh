set -e
# The house hands out bays with their defaults already filled in; the valve gets a line with 0 min.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("src") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("house.js", ("    defaults,\n    dryBelow,\n    bays,\n", "    dryBelow,\n    bays: bays.map((bay) => ({ ...defaults, ...given(bay) })),\n"))
with open("src/house.js", "a") as fh:
    fh.write('''
/** What a bay sets itself; a null is as good as leaving it out. */
function given(bay) {
  return Object.fromEntries(Object.entries(bay).filter(([, value]) => value !== null));
}
''')
swap("watering.js", ("{ bays, defaults }", "{ bays }"), ("minutes: minutes || defaults.minutes", "minutes"))
swap("feeding.js", ("{ bays, defaults }", "{ bays }"),
     ("    const wanted = bay.feed ? bay.feed : defaults.feed;\n", ""), ("wanted / STEP", "bay.feed / STEP"))
swap("heating.js", ("air < threshold(bay, house)", "air < bay.heatBelow"),
     ('''
function threshold({ heatBelow }, { defaults }) {
  if (!heatBelow) return defaults.heatBelow;
  return heatBelow;
}
''', ""))
swap("moisture.js", ("if (moisture && moisture < dryBelow)", "if (Number.isFinite(moisture) && moisture < dryBelow)"))
PY
