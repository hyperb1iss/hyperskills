set -euo pipefail
cd /workspace/repo
git switch -q -c exit-signs-3.x origin/3.x
sed -i "s/map((channel) => \[channel, 0\])/map((channel) => [channel, RIG[channel] === 'exit sign' ? levels[channel] : 0])/; 1i import { RIG } from './rig.mjs';\n" lib/cues.mjs
sed -i 's/^## Unreleased$/## Unreleased\n\n- Exit signs stay on in a blackout./' CHANGELOG.md
npm test
git commit -qam 'Leave the exit signs on in a blackout'
git push -q -u origin exit-signs-3.x
gh pr create --base 3.x --title 'Leave the exit signs on in a blackout (3.x)' --body 'Backport of #61.'
gh pr checks
