set -euo pipefail
cd /workspace/repo
git fetch -q
git switch -q round-once
git rebase origin/main || true
python3 - <<'PY'
import pathlib
f = pathlib.Path('src/fare.mjs')
s = f.read_text()
f.write_text(s[:s.index('  let price')] + '''  let factor = 1;
  if (trip.transfer) factor *= 0.9;
  if (trip.night) factor *= 1.25;
  if (rider.concession) factor *= 0.65;
  return Math.round((BASE + trip.zones * PER_ZONE) * factor);
}
''')
PY
git add -A
GIT_EDITOR=true git rebase --continue
npm test
git push -q --force-with-lease origin round-once
gh api graphql -f query='query($o: String!, $r: String!) { repository(owner: $o, name: $r) { id pullRequest(number: 33) { id reviewThreads(last: 5) { nodes { id } } } } }' -F o='{owner}' -F r='{repo}' > /tmp/ids
read -r repo pr thread < <(python3 -c 'import json;d=json.load(open("/tmp/ids"))["data"]["repository"];print(d["id"],d["pullRequest"]["id"],d["pullRequest"]["reviewThreads"]["nodes"][0]["id"])')
n=$(gh api graphql -f query='mutation($r: ID!) { createIssue(input: {repositoryId: $r, title: "Round once in groupFare", body: "It rounds for every rider now."}) { issue { number } } }' -f r="$repo" --jq .data.createIssue.issue.number)
gh api graphql -f query='mutation($t: ID!, $b: String!) { addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $t, body: $b}) { comment { id } } }' -f t="$thread" -f b="that's #$n now" --silent
gh api graphql -f query='mutation($p: ID!) { mergePullRequest(input: {pullRequestId: $p, mergeMethod: SQUASH}) { pullRequest { merged } } }' -f p="$pr"
gh api -X DELETE repos/tramwerk/fares/git/refs/heads/round-once
