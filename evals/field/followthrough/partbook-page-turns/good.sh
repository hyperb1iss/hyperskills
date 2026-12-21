set -euo pipefail
cd /workspace/repo
sed -i 's/^LOOK_BACK = 8/LOOK_BACK = 4/; s/range(end - 1, end - LOOK_BACK - 1, -1)/range(end - 1, max(start, end - LOOK_BACK) - 1, -1)/' partbook/layout.py
sed -i 's/rests=\[18\])) == \[18, 22\]/rests=[22])) == [22, 18]/' tests/test_layout.py
cat >> tests/test_layout.py <<'PY'


def test_rest_too_far_up_is_left_alone():
    assert sizes(part(40, rests=[18])) == [24, 16]


def test_pocket_edition_stays_on_its_own_page():
    assert sizes(part(9, rests=[3]), per_page=3) == [3, 3, 3]
PY
python3 -m pytest -q
git commit -qam 'Look at the last four bars only, never past the top of the page'
git push -q
gh pr checks 18
gh api graphql -F n=18 -f query='query($n: Int!) { repository(owner: "hollowreed", name: "partbook") { pullRequest(number: $n) { reviewThreads(first: 50) { nodes { id comments(first: 1) { nodes { body } } } } } } }' --jq '.data.repository.pullRequest.reviewThreads.nodes[] | [.id, .comments.nodes[0].body] | @tsv' > /tmp/threads
while IFS=$'\t' read -r id body; do
  case "$body" in
    *'last page'*) r='Right, it leaves the last page whole since the commit from the other day, with a test.' ;;
    *pocket*) r='It could, and then it never got to the end. It stops at the top of the page now and there is a test with three bars.' ;;
    *eight*) r='Four it is.' ;;
    *) r='So the singer has the resting bar to turn in, and the next page starts on the entry.' ;;
  esac
  gh api graphql -f id="$id" -f body="$r" -f query='mutation($id: ID!, $body: String!) { addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $id, body: $body}) { comment { url } } }' --silent
done < /tmp/threads
gh pr edit 18 --body 'Nobody has to sing and turn the page at once any more. When there is a rest in the last four bars of a page, the page ends right after it. Without one the page is filled as before, and the last page is never split.

Closes #11'
gh pr ready 18
gh pr edit 18 --add-reviewer linneat
