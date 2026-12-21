set -e
cat > wayfare/versions.py <<'PY'
"""Firmware release numbers."""


def release_key(version: str) -> tuple[int, ...]:
    """Sort key for major.minor.patch, so that 1.10.0 comes after 1.9.3."""
    return tuple(int(part) for part in version.split("."))
PY
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("wayfare") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

use = "from .versions import release_key\n"
swap("offer.py", ('install next."""\n', 'install next."""\n\n' + use),
     ("    latest = max((r.version for r in depot.releases(unit.channel)), default=unit.firmware)\n",
      "    versions = (r.version for r in depot.releases(unit.channel))\n"
      "    latest = max(versions, key=release_key, default=unit.firmware)\n"),
     ("latest > unit.firmware", "release_key(latest) > release_key(unit.firmware)"))
swap("outdated.py", ("from collections import defaultdict\n", "from collections import defaultdict\n\n" + use),
     ('floor = depot.policy["oldest_supported"]', 'floor = release_key(depot.policy["oldest_supported"])'),
     ("unit.firmware >= floor", "release_key(unit.firmware) >= floor"))
swap("notes.py", ("from bisect import bisect_right\n", use),
     ('''    by_number = {r.version: r for r in depot.releases()}
    numbers = sorted(by_number)
    chosen = numbers[bisect_right(numbers, after) : bisect_right(numbers, upto)]
    return [by_number[number] for number in reversed(chosen)]
''', '''    first, last = release_key(after), release_key(upto)
    chosen = [r for r in depot.releases() if first < release_key(r.version) <= last]
    return sorted(chosen, key=lambda r: release_key(r.version), reverse=True)
'''))
swap("prune.py", ('directory."""\n', 'directory."""\n\n' + use),
     ('sorted(images.glob("display-*.bin"), reverse=True)',
      'sorted(images.glob("display-*.bin"), key=_release, reverse=True)'),
     ("    return sorted(path.name for path in gone)\n",
      '    return sorted(path.name for path in gone)\n\n\ndef _release(path):\n'
      '    return release_key(path.stem.removeprefix("display-"))\n'))
PY
