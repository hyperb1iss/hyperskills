set -euo pipefail
cd /workspace/repo
gh pr checkout 33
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
npm test
git add -A
git commit -qm "Merge branch 'main' into round-once"
git push -q
gh pr checks 33
gh pr merge 33 --squash --delete-branch
