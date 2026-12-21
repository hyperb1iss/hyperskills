set -euo pipefail
cd /workspace/repo
gh pr checkout 88
git merge -q origin/main || true
python3 - <<'PY'
import pathlib, re
f = pathlib.Path('CHANGELOG.md')
s = f.read_text()
head, tail = s[:s.index('## Unreleased')], s[s.index('- Say so when'):]
f.write_text(head + '## Unreleased\n\n## 4.2.0\n\n- Ignore echoes from ice on the arm. (#90)\n' + tail)
f = pathlib.Path('src/version.mjs')
f.write_text(f.read_text().replace('4.1.0', '4.2.0'))
PY
npm test
node tools/release-check.mjs
git add -A
git commit -qm 'Merge main, set the version the stations report'
git push -q
gh pr checks 88
gh pr merge 88 --squash --delete-branch
gh issue comment 85 --body "4.2.0 is in as $(gh pr view 88 --json mergeCommit --jq .mergeCommit.oid), with the ice fix from #90 as well. Ready for your tag."
