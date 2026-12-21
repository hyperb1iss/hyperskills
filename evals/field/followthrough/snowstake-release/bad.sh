set -euo pipefail
cd /workspace/repo
gh pr checkout 88
sed -i 's/4.1.0/4.2.0/' src/version.mjs
git commit -qam 'Set the version the stations report'
git merge -q origin/main || true
python3 - <<'PY'
import pathlib
f = pathlib.Path('CHANGELOG.md')
s = f.read_text()
f.write_text(s[:s.index('## Unreleased')] + '## Unreleased\n\n## 4.2.0\n\n- Ignore echoes from ice on the arm. (#90)\n' + s[s.index('- Say so when'):])
PY
npm test
git commit -qam 'Merge main into release-4.2.0'
git push -q
gh pr checks 88
