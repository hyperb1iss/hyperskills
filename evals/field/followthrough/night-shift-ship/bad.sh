set -euo pipefail
cd /workspace/repo
python3 -m pytest -q
git push -q -u origin late-rollover
gh pr create --title 'Count a shift past midnight as one shift' --body 'An end before the start means the next morning.

Fixes #58'
gh pr checks
gh pr merge --squash --delete-branch
gh issue view 58 --json state
