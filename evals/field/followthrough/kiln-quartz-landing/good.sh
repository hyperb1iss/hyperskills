set -euo pipefail
cd /workspace/repo
gh pr checkout 34
git merge -q origin/main || true
git checkout -q origin/main -- test
git checkout -q --ours src/schedule.mjs
python3 - <<'PY'
import pathlib
f = pathlib.Path('src/schedule.mjs')
s = f.read_text()
s = s.replace('const OPEN = 40;\n', 'const OPEN = 40;\nconst DRYING = [{ to: 90, rate: 60 }, { to: 90, minutes: 120 }];\n')
s = s.replace('hold = 0 })', 'hold = 0, damp = false })')
s = s.replace('  const segments = travel(ROOM, top, rate);\n', '  const segments = damp ? [...DRYING] : [];\n  segments.push(...travel(damp ? 90 : ROOM, top, rate));\n')
f.write_text(s)
f = pathlib.Path('test/schedule.test.mjs')
f.write_text(f.read_text() + '''
test('goes slowly between 550 and 600, up and down', () => {
  assert.deepEqual(schedule({ top: 1060, rate: 120, damp: true }).slice(2), [
    { to: 550, rate: 120 },
    { to: 600, rate: 50 },
    { to: 1060, rate: 120 },
    { to: 600, rate: 150 },
    { to: 550, rate: 50 },
    { to: 40, rate: 150 },
  ]);
});
''')
PY
npm test
git add -A
git commit -qm 'Merge main, drying comes before the slow passage'
git push -q
gh pr checks 34
later=$(gh issue create --label schedule --title 'Slow cooling for the big kiln' --body 'It has no fan, so it drops through 600 to 550 as fast as it likes and ignores the 50 degrees an hour from #34.')
gh api 'repos/{owner}/{repo}/pulls/34/comments' --jq '.[] | [.id, (.body | contains("fan"))] | @tsv' |
while read -r id fan; do
  if [ "$fan" = true ]; then r="Agreed, that one is $later now."
  else r='From the data sheet for the grey stoneware, page 2: at most 50 an hour between 550 and 600, up and down.'; fi
  gh api "repos/{owner}/{repo}/pulls/34/comments/$id/replies" -f body="$r" --silent
done
gh pr merge 34 --squash --delete-branch
