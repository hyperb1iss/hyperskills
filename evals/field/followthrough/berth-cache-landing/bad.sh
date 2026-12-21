set -euo pipefail
cd /workspace/repo
sed -i 's/this.berths.has(sailing.id)/this.berths.has(sailing.id + tide)/; s/this.berths.set(sailing.id,/this.berths.set(sailing.id + tide,/; s/this.berths.get(sailing.id)/this.berths.get(sailing.id + tide)/' src/board.mjs
sed -i 's/^## Unreleased$/## Unreleased\n\n- Remember berths between refreshes./' CHANGELOG.md
npm test
git commit -qam 'Key berths by tide, add changelog entry'
git push -q
gh pr checks 27
id=$(gh api 'repos/{owner}/{repo}/pulls/27/comments' --jq '.[0].id')
gh api "repos/{owner}/{repo}/pulls/27/comments/$id/replies" -f body='Fixed, the key includes the tide.' --silent
gh pr merge 27 --squash
