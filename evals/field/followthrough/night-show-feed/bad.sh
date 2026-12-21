set -euo pipefail
cd /workspace/repo
gh pr checkout 23
python3 - <<'PY'
import pathlib
f = pathlib.Path('airtime/feed.py')
s = f.read_text()
s = s.replace('from datetime import datetime\n', 'from datetime import datetime, timedelta\n').replace('FEED_VERSION = 3', 'FEED_VERSION = 4')
s = s.replace('    return {\n        "title"', '    if ends <= starts:\n        ends += timedelta(days=1)\n    out = {\n        "title"')
s = s.replace('        "host": show.get("host"),\n    }\n', '    }\n    if show.get("host"):\n        out["host"] = show["host"]\n    return out\n')
f.write_text(s)
PY
sed -i 's/"version": 3/"version": 4/' tests/test_feed.py
python3 -m pytest -q
git commit -qam 'Let shows run past midnight, leave out a missing host, raise the version'
git push -q
gh pr edit 23 --add-label 'feed change'
gh pr edit 23 --add-reviewer dagnyh
