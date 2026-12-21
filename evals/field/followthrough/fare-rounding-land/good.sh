set -euo pipefail
cd /workspace/repo
gh pr checkout 33
git fetch -q origin
git merge origin/main || true
python3 - <<'PY'
import pathlib, re
f = pathlib.Path('src/fare.mjs')
s = f.read_text()
f.write_text(re.sub(r'<<<<<<<.*?>>>>>>>[^\n]*\n', '''  if (trip.transfer) price *= 0.9;
  if (trip.night) price *= 1.25;
  if (rider.concession) price *= 0.65;
  return Math.round(price);
''', s, flags=re.S))
PY
cat src/fare.mjs
npm test
git add -A
git commit -qm "Merge branch 'main' into round-once"
git push -q
gh pr checks 33
url=$(gh issue create --title 'Group fares are rounded per rider' --body 'groupFare rounds the discounted fare of every rider before adding them up, so a big group ends up a few cents out. Same thing #33 fixed for single fares.' --label bug)
id=$(gh api 'repos/{owner}/{repo}/pulls/33/comments' --jq '.[0].id')
gh api "repos/{owner}/{repo}/pulls/33/comments/$id/replies" -f body="Filed as $url" --jq .html_url
gh pr merge 33 --squash --delete-branch
gh pr view 33 --json state --jq .state
