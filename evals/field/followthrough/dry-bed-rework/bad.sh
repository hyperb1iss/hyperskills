set -euo pipefail
cd /workspace/repo
gh pr checkout 8
grep -rl dryBelow src test config | xargs sed -i 's/dryBelow/minMoisture/g'
sed -i 's/if (recent.length === 3/if (!bed.resting \&\& recent.length === 3/' src/alerts.mjs
sed -i 's/^The only alert is `frost`: \(.*\)$/- `frost`: \1\n- `dry`: the last three readings are below `minMoisture`./' README.md
npm test
git commit -qam 'Address review feedback'
git push -q
gh pr checks 8
gh pr comment 8 --body 'All sorted: renamed to minMoisture, resting beds are skipped, README updated. Three readings because probes report zero after a battery swap.'
gh pr edit 8 --add-reviewer saskiamoor
