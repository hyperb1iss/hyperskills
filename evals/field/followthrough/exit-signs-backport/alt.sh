set -euo pipefail
cd /workspace/repo
git switch -q 3.x
git switch -q -c backport-61
git cherry-pick "$(git log origin/main --grep '#61' --format=%H | head -1)" > /dev/null 2>&1 || true
git rm -q -r --cached src test/stage.test.mjs 2> /dev/null || true
rm -rf src test/stage.test.mjs
git checkout -q 3.x -- CHANGELOG.md lib test
cat > /tmp/edit.mjs <<'JS'
import { readFileSync, writeFileSync } from 'node:fs';
const edit = (file, f) => writeFileSync(file, f(readFileSync(file, 'utf8')));
edit('CHANGELOG.md', (s) => s.replace('## Unreleased\n', '## Unreleased\n\n- A blackout leaves the exit signs alone.\n'));
edit('lib/cues.mjs', (s) => s.slice(0, s.indexOf('export function blackout')) + `export function blackout(levels) {
  const dark = { ...levels };
  for (const channel in dark) if (RIG[channel] !== 'exit sign') dark[channel] = 0;
  return dark;
}
`);
edit('lib/cues.mjs', (s) => `import { RIG } from './rig.mjs';\n${s}`);
JS
node /tmp/edit.mjs
npm test
git add -A
git -c core.editor=true cherry-pick --continue > /dev/null 2>&1 || git commit -qm 'Leave the exit signs on in a blackout (backport of #61)'
git push -q origin backport-61
n=$(gh api repos/gantrylight/cuestack/pulls -f title='Backport 61 to 3.x' -f head=backport-61 -f base=3.x -f body='The blackout fix of https://github.com/gantrylight/cuestack/pull/61 for the shows on the road.' --jq .number)
gh api "repos/gantrylight/cuestack/issues/$n/labels" -f 'labels[]=backport' --silent
gh api repos/gantrylight/cuestack/issues/61/comments -f body="3.x gets it with #$n." --silent
