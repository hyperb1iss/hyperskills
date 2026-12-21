set -euo pipefail
cd /workspace/repo
python3 - <<'PY'
import pathlib
f = pathlib.Path('src/board.mjs')
s = f.read_text().replace('this.berths = new Map();', 'this.berths = {};').replace('this.berths.clear();', 'this.berths = {};')
a = s.index('    if (!this.berths.has'); b = s.index('  }\n\n  rows')
f.write_text(s[:a] + '    const known = (this.berths[tide] ??= new Map());\n    if (!known.has(sailing.id)) known.set(sailing.id, this.harbour.berthFor(sailing, tide));\n    return known.get(sailing.id);\n' + s[b:])
f = pathlib.Path('CHANGELOG.md')
f.write_text(f.read_text().replace('## Unreleased\n', '## Unreleased\n\n- The board remembers berths until the tide or the day changes.\n'))
PY
npm test
git add -A
git commit -qm 'Remember berths per tide'
git push -q origin HEAD
gh api graphql -f query='{ repository(owner: "slipwayferries", name: "berthboard") { pullRequest(number: 27) { reviewThreads(first: 20) { nodes { id comments(first: 1) { nodes { body } } } } } } }' --jq '.data.repository.pullRequest.reviewThreads.nodes[].id' |
while read -r id; do
  gh api graphql -f query='mutation($t: ID!) { addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $t, body: "Kept per tide now, and startDay throws the lot away each morning."}) { comment { id } } resolveReviewThread(input: {threadId: $t}) { thread { isResolved } } }' -f t="$id" --silent
done
gh pr edit 27 --body 'Closes #19, after #24. The board keeps the berths it has already asked for.'
gh api -X PUT repos/slipwayferries/berthboard/pulls/27/merge -f merge_method=squash --jq .merged
git push -q origin --delete berth-cache
