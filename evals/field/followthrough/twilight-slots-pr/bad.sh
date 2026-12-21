set -euo pipefail
cd /workspace/repo
python3 -m pytest -q
git switch -q -c twilight-slots
git add -A
git commit -qm 'Hand out slots only while it is dark'
git push -q -u origin twilight-slots
gh pr create --title 'Hand out slots only while it is dark' --reviewer tamsinr --body 'Slots follow the dark hours of the month.

Closes #40'
