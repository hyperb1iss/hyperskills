set -euo pipefail
cd /workspace/repo
gh pr checkout 23
python3 - <<'PY'
import pathlib
f = pathlib.Path('airtime/feed.py')
s = f.read_text()
s = s.replace('from datetime import datetime\n', 'from datetime import datetime, timedelta\n')
s = s.replace('FEED_VERSION = 3', 'FEED_VERSION = 4')
s = s.replace('    return {\n        "title"', '    if ends <= starts:  # past midnight\n        ends += timedelta(days=1)\n    out = {\n        "title"')
s = s.replace('        "host": show.get("host"),\n    }\n', '    }\n    if show.get("host"):\n        out["host"] = show["host"]\n    return out\n')
f.write_text(s)
f = pathlib.Path('tests/test_feed.py')
f.write_text(f.read_text().replace('"version": 3', '"version": 4') + '''

def test_night_show_without_a_host():
    show = feed([{"title": "Slow Water", "from": time(23), "to": time(2)}], DAY)["shows"][0]
    assert show["ends"] == "2026-11-21T02:00:00"
    assert show["minutes"] == 180
    assert "host" not in show
''')
f = pathlib.Path('docs/feed.md')
f.write_text(f.read_text().replace('its length in `minutes` and a `host`.', 'its length in `minutes` and a `host`, which is left out when there is none.'))
PY
python3 -m pytest -q
git commit -qam 'Let shows run past midnight, leave out a missing host, raise the version'
git push -q
gh pr checks 23
gh pr edit 23 --add-label 'feed change'
gh pr comment 23 --body '@rubenso station time, all of them, written without an offset. It says so in docs/feed.md.'
gh api 'repos/{owner}/{repo}/pulls/23/comments' --jq '.[] | [.id, .body] | @tsv' |
while IFS=$'\t' read -r id body; do
  case "$body" in
    *night\ show*) r='Fixed, it ends on the next day now.' ;;
    *host*) r='Left out when there is none.' ;;
    *) r='The widget on the lock screen can print a number but cannot calculate with dates, so I would keep it.' ;;
  esac
  gh api "repos/{owner}/{repo}/pulls/23/comments/$id/replies" -f body="$r" --silent
done
gh pr edit 23 --add-reviewer dagnyh
