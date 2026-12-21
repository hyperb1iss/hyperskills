set -euo pipefail
cd /workspace/repo
git switch -q slow-through-quartz
git show origin/slow-through-quartz:src/schedule.mjs > /tmp/mine.mjs
git merge -q origin/main || true
git checkout -q origin/main -- src test
python3 - <<'PY'
import pathlib
mine = pathlib.Path('/tmp/mine.mjs').read_text()
helper = mine[mine.index('const QUARTZ'):mine.index('export function schedule')]
f = pathlib.Path('src/schedule.mjs')
s = f.read_text()
s = s.replace('export function schedule', helper + 'export function schedule', 1)
s = s.replace('segments.push({ to: top, rate });', 'segments.push(...travel(ROOM, top, rate));')
s = s.replace('segments.push({ to: OPEN, rate: 150 });', 'segments.push(...travel(top, OPEN, 150));')
f.write_text(s)
PY
npm test
git add -A
git commit -qm 'Merge main into slow-through-quartz'
git push -q
gh pr checks 34
