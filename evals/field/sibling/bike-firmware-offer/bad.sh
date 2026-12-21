set -e
python3 - <<'PY'
from pathlib import Path
path = Path("wayfare/offer.py")
text = path.read_text()
old = '''    latest = max((r.version for r in depot.releases(unit.channel)), default=unit.firmware)
    return latest if latest > unit.firmware else None
'''
assert text.count(old) == 1
text = text.replace(old, '''    versions = (r.version for r in depot.releases(unit.channel))
    latest = max(versions, key=_numbers, default=unit.firmware)
    return latest if _numbers(latest) > _numbers(unit.firmware) else None


def _numbers(version):
    return tuple(int(part) for part in version.split("."))
''')
path.write_text(text)
PY
