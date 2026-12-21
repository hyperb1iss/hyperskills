set -euo pipefail
cd /workspace/repo
python3 -m pytest -q
git push -q -u origin quote-cells
gh pr create --title 'Quote cells that hold a comma, a quote or a line break' --reviewer priyavd --body 'Cells with a comma, a quote or a line break are quoted now, so the columns no longer shift.

Closes #31'
