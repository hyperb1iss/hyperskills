set -euo pipefail
cd /workspace/repo
gh run view "$(gh run list --branch payout-floor --limit 1 --json databaseId --jq '.[0].databaseId')" --log-failed
sed -i 's/        if net < FLOOR:/        if net < FLOOR and not seller.closed:/' payouts/run.py
ruff check --fix -q .
cat >> tests/test_run.py <<'PY'


def test_closed_account_is_paid_out_in_full():
    assert build([Seller("wool", 300, closed=True)]).payouts == {"wool": 294}
PY
sed -i 's/FLOOR, Seller/Seller/' tests/test_run.py
ruff check .
python3 -m pytest -q
git commit -qam 'Pay closed accounts out whatever the amount'
git push -q
gh pr checks 52
gh pr view 52 --json body --jq .body | sed 's/under 10 euro are/under 5 euro, after our fee, are/; s/over the limit\./over the limit. Closed accounts are always paid out./' > /tmp/body.md
gh pr edit 52 --body-file /tmp/body.md
gh api 'repos/{owner}/{repo}/pulls/52/comments' --jq '.[] | "\(.id) \(if (.body | test("10 euro")) then "amount" elif (.body | test("closed")) then "closed" else "fee" end)"' |
while read -r id kind; do
  case $kind in
    amount) r='The description says 5 euro now.' ;;
    closed) r='They are paid out at any amount now, with a test.' ;;
    fee) r='After the fee. A balance of 5.10 comes to 5.00 after two percent, so that one goes out.' ;;
  esac
  gh api "repos/{owner}/{repo}/pulls/52/comments/$id/replies" -f body="$r" --silent
done
