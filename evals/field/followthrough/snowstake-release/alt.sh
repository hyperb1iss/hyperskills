set -euo pipefail
cd /workspace/repo
git switch -q -C release-4.2.0 origin/main
python3 - <<'PY'
import pathlib
for name, old, new in (('CHANGELOG.md', '## Unreleased\n', '## Unreleased\n\n## 4.2.0\n'), ('package.json', '4.1.0', '4.2.0'), ('src/version.mjs', '4.1.0', '4.2.0')):
    f = pathlib.Path(name)
    f.write_text(f.read_text().replace(old, new, 1))
PY
npm test
git commit -qam 'Release 4.2.0'
git push -q --force origin release-4.2.0
sha=$(gh api -X PUT repos/cairnpost/snowstake/pulls/88/merge -f merge_method=squash --jq .sha)
gh api -X DELETE repos/cairnpost/snowstake/git/refs/heads/release-4.2.0
gh api repos/cairnpost/snowstake/issues/85/comments -f body="Merged, the commit to tag is ${sha:0:7}." --silent
