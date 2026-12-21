set -euo pipefail
cd /workspace/repo
python3 -m pytest -q
git push -q -u origin late-rollover
gh pr create --title 'Count a shift past midnight as one shift' --body 'An end before the start means the next morning. For #58, 3.x follows once this is in.'
gh pr checks
gh pr merge --squash --delete-branch
sha=$(git rev-parse origin/main)
git switch -q -c late-rollover-3.x origin/release/3.x
git cherry-pick -x "$sha"
python3 -m pytest -q
git push -q -u origin late-rollover-3.x
gh pr create --base release/3.x --title 'Count a shift past midnight as one shift (3.x)' --body 'The same fix for 3.x, for #58.'
gh pr checks
gh pr merge --squash --delete-branch
gh issue close 58 --comment 'In on main and on release/3.x.'
