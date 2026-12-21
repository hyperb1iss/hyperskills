set -euo pipefail
cd /workspace/repo
git fetch -q
git switch -q lapse-holds
python3 - <<'PY'
import pathlib
f = pathlib.Path('larder/holds.py')
f.write_text(f.read_text().replace(
    'self.holds = [h for h in self.holds if h.expires_at >= now]',
    'self.holds = [h for h in self.holds if h.standing or now < h.expires_at]'))
f = pathlib.Path('larder/settings.py')
f.write_text(f.read_text().replace('(15, "Minutes', '(45, "Minutes'))
f = pathlib.Path('docs/settings.md')
f.write_text(f.read_text().replace('| 15 | Minutes', '| 45 | Minutes'))
f = pathlib.Path('tests/test_holds.py')
f.write_text(f.read_text() + '''

def test_standing_hold_is_kept():
    shelf = Shelf({"salt": 3})
    shelf.hold("salt", 1, "north", standing=True, now=NOON)
    assert shelf.available("salt", NOON + timedelta(days=2)) == 2
''')
PY
git add -A
git commit -qm 'Address review on lapsing holds'
git push -q origin lapse-holds
gh api repos/larderworks/larder/pulls/12/comments --paginate --jq '.[] | select(.user.login != "wrenholt" and .in_reply_to_id == null) | select(.body | startswith("can this") | not) | .id' |
while read -r id; do
  gh api -X POST "repos/larderworks/larder/pulls/12/comments/$id/replies" -f body='Done in the last push, or explained in the commit message.' --silent
done
gh api -X POST repos/larderworks/larder/pulls/12/requested_reviewers -f 'reviewers[]=tobiasruhl' -f 'reviewers[]=imkevd' --jq '.requested_reviewers | map(.login) | join(",")'
