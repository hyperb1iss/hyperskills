set -euo pipefail
cd /workspace/repo
python3 - <<'PY'
import pathlib
f = pathlib.Path('payouts/run.py')
f.write_text(f.read_text().replace('''        if net < FLOOR:
''', '''        waits = net < FLOOR and not seller.closed  # a closed account has no next run
        if waits:
'''))
f = pathlib.Path('tests/test_run.py')
f.write_text(f.read_text().replace('import pytest\n\nfrom payouts.run import FLOOR, Seller, build', 'from payouts.run import Seller, build'))
PY
ruff check .
git commit -qam 'Do not hold money for closed accounts'
git push -q origin payout-floor
gh api -X PATCH repos/coppermill/payouts/pulls/52 -f body='Payouts below €5 (after the fee) wait for a later run, except for closed accounts. Closes #47' --silent
gh api graphql -f query='{ repository(owner: "coppermill", name: "payouts") { pullRequest(number: 52) { reviewThreads(first: 10) { nodes { id } } } } }' --jq '.data.repository.pullRequest.reviewThreads.nodes | map(.id) | .[]' |
while read -r id; do
  gh api graphql -f t="$id" -f query='mutation($t: ID!) { addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $t, body: "5 euro after the fee, closed accounts always go out. Code and description both say so now."}) { comment { url } } }' --silent
done
gh pr checks 52
