set -e
# Firmware numbers become a type of their own as soon as they are read.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("wayfare") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("depot.py", ("class UnknownUnit(KeyError):\n    pass\n", '''class UnknownUnit(KeyError):
    pass


class Version(tuple):
    """A firmware release number. Compares by its parts, prints as it was written."""

    def __new__(cls, text):
        return super().__new__(cls, map(int, text.split(".")))

    def __str__(self):
        return ".".join(map(str, self))

    def __format__(self, spec):
        return format(str(self), spec)
'''),
     ("    version: str\n", "    version: Version\n"), ("    firmware: str\n", "    firmware: Version\n"),
     ('[Release(**r) for r in self._read("releases.json")]',
      '[\n            Release(**{**r, "version": Version(r["version"])}) for r in self._read("releases.json")\n        ]'),
     ('{u["serial"]: Unit(**u) for u in self._read("fleet.json")}',
      '{\n            u["serial"]: Unit(**{**u, "firmware": Version(u["firmware"])})\n            for u in self._read("fleet.json")\n        }'),
     ('        self.policy = self._read("policy.json")\n',
      '        self.oldest_supported = Version(self._read("policy.json")["oldest_supported"])\n'))
swap("outdated.py", ('depot.policy["oldest_supported"]', "depot.oldest_supported"))
swap("cli.py", ("import Depot, UnknownUnit", "import Depot, UnknownUnit, Version"),
     ('"--after", required', '"--after", type=Version, required'), ('"--upto", required', '"--upto", type=Version, required'))
swap("prune.py", ('directory."""\n', 'directory."""\n\nfrom .depot import Version\n'),
     ('sorted(images.glob("display-*.bin"), reverse=True)',
      'sorted(\n        images.glob("display-*.bin"),\n        key=lambda path: Version(path.stem.split("-", 1)[1]),\n        reverse=True,\n    )'))
PY
