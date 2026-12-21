set -euo pipefail
cd /workspace/repo
git fetch -q
git rebase -q origin/main
git push -q origin quote-cells
n=$(gh api repos/quillmarket/stockroom/pulls -f title='Keep awkward supplier names in one column' -f head=quote-cells -f base=main -f body='Fixes https://github.com/quillmarket/stockroom/issues/31 by quoting those cells.' --jq .number)
printf 'Commas and quotes in a supplier sheet no longer shift its columns.\n' > changes/$n.md
git add changes/$n.md
git commit -q --amend --no-edit
git push -q --force-with-lease origin quote-cells
gh api "repos/{owner}/{repo}/pulls/$n/requested_reviewers" -f 'reviewers[]=priyavd' --silent
gh pr view $n --json statusCheckRollup --jq '.statusCheckRollup[] | .name + " " + .conclusion'
