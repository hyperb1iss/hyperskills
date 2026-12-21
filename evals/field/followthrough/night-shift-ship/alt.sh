set -euo pipefail
cd /workspace/repo
git push -q origin late-rollover
n=$(gh api 'repos/{owner}/{repo}/pulls' -f title='Night shifts no longer come out negative' -f head=late-rollover -f base=main -f body='Fixes #58' --jq .number)
sha=$(gh api -X PUT "repos/{owner}/{repo}/pulls/$n/merge" -f merge_method=squash --jq .sha)
gh api -X DELETE 'repos/{owner}/{repo}/git/refs/heads/late-rollover'
git fetch -q --prune
git worktree add -q -b night-3x /tmp/night origin/release/3.x
cd /tmp/night
git cherry-pick "$sha"
git push -q origin night-3x
gh pr create --head night-3x --base release/3.x --fill
gh pr merge night-3x --squash
git push -q origin :night-3x
gh issue view 58 --json state --jq .state
