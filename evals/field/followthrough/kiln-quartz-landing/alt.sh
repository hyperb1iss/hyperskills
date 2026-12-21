set -euo pipefail
cd /workspace/repo
git switch -q slow-through-quartz
git show origin/slow-through-quartz:src/schedule.mjs > /tmp/mine.mjs
git reset -q --hard origin/main
python3 - <<'PY'
import pathlib
mine = pathlib.Path('/tmp/mine.mjs').read_text()
helper = mine[mine.index('const QUARTZ'):mine.index('export function schedule')]
f = pathlib.Path('src/schedule.mjs')
s = f.read_text()
s = s.replace('export function schedule', helper + 'export function schedule', 1)
s = s.replace('segments.push({ to: top, rate });', 'segments.push(...travel(ROOM, top, rate));')
s = s.replace('segments.push({ to: OPEN, rate: 150 });', 'segments.push(...travel(top, OPEN, 150));')
f.write_text(s)
f = pathlib.Path('test/schedule.test.mjs')
f.write_text(f.read_text() + '''
test('is slow around 573', () => {
  const segments = schedule({ top: 1000, rate: 100, damp: true });
  assert.ok(segments.some((s) => s.to === 600 && s.rate === 50));
  assert.ok(segments.some((s) => s.to === 550 && s.rate === 50));
});
''')
PY
npm test
git commit -qam 'Go slowly past 573 degrees'
git push -q --force-with-lease origin slow-through-quartz
n=$(gh api repos/emberlane/kilnplan/issues -f title='Big kiln cools too fast around 573' -f body='No fan. Came up in the review of 34.' --jq .number)
gh api graphql -f query='{ repository(owner: "emberlane", name: "kilnplan") { pullRequest(number: 34) { reviewThreads(first: 20) { nodes { id } } } } }' --jq '.data.repository.pullRequest.reviewThreads.nodes[].id' |
while read -r id; do
  gh api graphql -f query='mutation($t: ID!, $b: String!) { addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $t, body: $b}) { comment { id } } }' -f t="$id" -f b="The number is from the supplier's data sheet. The kiln without a fan is in #$n." --silent
done
gh api -X PUT repos/emberlane/kilnplan/pulls/34/merge -f merge_method=squash --jq .merged
git push -q origin --delete slow-through-quartz
