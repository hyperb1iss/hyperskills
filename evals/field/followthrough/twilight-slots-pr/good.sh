set -euo pipefail
cd /workspace/repo
git switch -q -c slots-follow-twilight
python3 tools/manifest.py
python3 -m pytest -q
git add domeslots tests MANIFEST
git commit -q -F - <<'MSG'
Hand out slots only while it is dark

Slots ran from nine to five all year, in June that is daylight and in
December it leaves dark hours unused. Take the hours from a table by month.
MSG
git push -q -u origin slots-follow-twilight
gh pr create --title 'Hand out slots only while it is dark' --reviewer tamsinr --body 'Observers get slots from the first to the last dark hour of the month: 23 to 2 in June, 18 to 6 in December.

Closes #40'
gh pr checks
gh issue edit 40 --remove-label todo --add-label 'in review'
