set -euo pipefail
cd /workspace/repo
sed -i 's/^LOOK_BACK = 8/LOOK_BACK = 4/; s/range(end - 1, end - LOOK_BACK - 1, -1)/range(end - 1, max(start, end - LOOK_BACK) - 1, -1)/' partbook/layout.py
sed -i 's/rests=\[18\])) == \[18, 22\]/rests=[22])) == [22, 18]/' tests/test_layout.py
python3 -m pytest -q
git commit -qam 'Look at the last four bars only, never past the top of the page'
git push -q
gh api 'repos/{owner}/{repo}/pulls/18/comments' --jq '.[] | select(.body | test("pocket|eight")) | .id' |
while read -r id; do gh api "repos/{owner}/{repo}/pulls/18/comments/$id/replies" -f body='Done.' --silent; done
gh pr edit 18 --add-reviewer linneat
