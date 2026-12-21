set -euo pipefail
cd /workspace/repo
git switch -q show-ends
cat > /tmp/entry.py <<'PY'
def entry(show, day):
    starts, ends = (datetime.combine(day, show[k]) for k in ("from", "to"))
    if show["to"] < show["from"]:
        ends += timedelta(days=1)
    fields = {"title": show["title"], "starts": starts.isoformat(), "ends": ends.isoformat(), "minutes": (ends - starts) // timedelta(minutes=1), "host": show.get("host")}
    return {k: v for k, v in fields.items() if v is not None}


PY
python3 - <<'PY'
import pathlib
f = pathlib.Path('airtime/feed.py')
s = f.read_text().replace('import datetime\n', 'import datetime, timedelta\n').replace('= 3', '= 4')
f.write_text(s[:s.index('def entry')] + pathlib.Path('/tmp/entry.py').read_text() + s[s.index('def feed'):])
PY
sed -i 's/"version": 3/"version": 4/' tests/test_feed.py
python3 -m pytest -q
git commit -qam 'Address review'
git push -q origin show-ends
gh api repos/saltmarshfm/airtime/issues/23/labels -f 'labels[]=feed change' --silent
gh api repos/saltmarshfm/airtime/issues/23/comments -f body='Those are local times at the station, without a time zone.' --silent
gh api repos/saltmarshfm/airtime/pulls/23/comments --jq '.[].id' |
while read -r id; do gh api "repos/saltmarshfm/airtime/pulls/23/comments/$id/replies" -f body='Done. The minutes are for the lock screen widget, it has no date arithmetic.' --silent; done
gh api repos/saltmarshfm/airtime/pulls/23/requested_reviewers -f 'reviewers[]=dagnyh' --silent
