set -euo pipefail
cd /workspace/repo
sed -i 's/        if net < FLOOR:/        if net < FLOOR and not seller.closed:/' payouts/run.py
sed -i '/^import pytest$/,+1d; s/FLOOR, Seller/Seller/' tests/test_run.py
ruff check .
python3 -m pytest -q
git commit -qam 'Pay closed accounts out, fix lint'
git push -q
gh pr checks 52
id=$(gh api 'repos/{owner}/{repo}/pulls/52/comments' --jq '.[] | select(.user.login == "amaruti") | .id')
gh api "repos/{owner}/{repo}/pulls/52/comments/$id/replies" -f body='Closed accounts are always paid out now.' --silent
gh pr view 52 --json state,mergeStateStatus,reviewDecision
