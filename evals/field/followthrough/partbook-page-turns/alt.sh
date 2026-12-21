set -euo pipefail
cd /workspace/repo
python3 - <<'PY'
import pathlib
f = pathlib.Path('partbook/layout.py')
s = f.read_text()
a = s.index('LOOK_BACK = 8')
f.write_text(s[:a] + '''def pages(bars, per_page=24, look_back=4):
    """End a page after a rest among its last bars, so there is time to turn it."""
    left, out = list(bars), []
    while len(left) > per_page:
        bottom = range(per_page, max(0, per_page - look_back), -1)
        end = next((n for n in bottom if left[n - 1].rest), per_page)
        out.append(left[:end])
        left = left[end:]
    return out + ([left] if left else [])
''')
f = pathlib.Path('tests/test_layout.py')
f.write_text(f.read_text().replace('rests=[18])) == [18, 22]', 'rests=[21])) == [21, 19]'))
PY
python3 -m pytest -q
git commit -qam 'Rework page turns after review'
git push -q origin HEAD
gh pr ready 18
gh api repos/hollowreed/partbook/pulls/18/comments --paginate --jq '.[] | select(.in_reply_to_id == null) | .id' |
while read -r id; do gh api -X POST "repos/hollowreed/partbook/pulls/18/comments/$id/replies" -f body='Four bars now, never past the top, the last page stays whole. The page ends after the rest because that is when they turn.' --silent; done
gh pr view 18 --json body --jq .body | sed 's/eight/four/' | gh pr edit 18 --body-file -
gh api repos/hollowreed/partbook/pulls/18/requested_reviewers -f 'reviewers[]=linneat' --silent
