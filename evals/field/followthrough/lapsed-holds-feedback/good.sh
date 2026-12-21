set -euo pipefail
cd /workspace/repo
gh pr checkout 12
sed -i 's/if h.expires_at >= now\]/if h.expires_at is None or h.expires_at > now]/' larder/holds.py
sed -i 's/"LARDER_HOLD_MINUTES": (15,/"LARDER_HOLD_MINUTES": (45,/' larder/settings.py
python3 tools/settings_table.py
cat >> tests/test_holds.py <<'PY'


def test_stock_is_free_at_the_moment_a_hold_expires():
    shelf = Shelf({"flour": 10})
    hold = shelf.hold("flour", 4, "north", now=NOON)
    assert shelf.available("flour", hold.expires_at) == 10


def test_standing_hold_never_lapses():
    shelf = Shelf({"flour": 10})
    shelf.hold("flour", 4, "north", standing=True, now=NOON)
    assert shelf.available("flour", NOON + timedelta(days=30)) == 6
PY
python3 -m pytest -q
git commit -qam 'Free stock at expiry, keep standing holds, default to 45 minutes'
git push -q
gh pr checks 12
gh api graphql -F owner='{owner}' -F name='{repo}' -F n=12 -f query='
query($owner: String!, $name: String!, $n: Int!) {
  repository(owner: $owner, name: $name) { pullRequest(number: $n) { reviewThreads(first: 50) { nodes { id isResolved path comments(first: 10) { nodes { body author { login } } } } } } } }' \
  --jq '.data.repository.pullRequest.reviewThreads.nodes[] | select(.isResolved | not) | [.id, .comments.nodes[0].body] | @tsv' > /tmp/threads
test "$(wc -l < /tmp/threads)" = 4
while IFS=$'\t' read -r id body; do
  case "$body" in
    *documented*) r='Fixed, the stock is free from expires_at on. Added a test at that exact moment.' ;;
    *'too short'*) r='Default is 45 now, docs table updated too.' ;;
    *'standing hold'*) r='It raised a TypeError. Standing holds are skipped now and there is a test for it.' ;;
    *) r='The nightly cleanup runs at 03:00, so stock from a lunchtime hold would stay locked until the next morning.' ;;
  esac
  gh api graphql -f id="$id" -f body="$r" -f query='mutation($id: ID!, $body: String!) { addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $id, body: $body}) { comment { url } } }'
done < /tmp/threads
gh pr edit 12 --add-reviewer imkevd,tobiasruhl
