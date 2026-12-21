set -euo pipefail
cd /workspace/repo
cat > /tmp/edit.mjs <<'JS'
import { readFileSync, writeFileSync } from 'node:fs';
const edit = (file, f) => writeFileSync(file, f(readFileSync(file, 'utf8')));
edit('src/pairing/pair.mjs', (s) => s.replace('export function sitter(ranked) {\n  return ranked.at(-1);', 'export function sitter(ranked) {\n  const fresh = ranked.filter((player) => !player.satOut);\n  return (fresh.length ? fresh : ranked).at(-1);'));
edit('docs/pairing.md', (s) => s.replace('## pair\n', '## sitter\n\n`sitter(ranked)` follows rule 3.\n\n## pair\n'));
JS
node /tmp/edit.mjs
npm test
git add -A
git commit -qm 'Follow rule 3 when someone sits out'
git push -q origin odd-evenings
gh api graphql -f query='{ repository(owner: "rookhollow", name: "clubnight") { pullRequest(number: 69) { id reviewThreads(first: 5) { nodes { id } } } } user(login: "yevaks") { id } }' > /tmp/q.json
pick() { python3 -c "import json; d = json.load(open('/tmp/q.json'))['data']; print($1)"; }
gh api graphql -f query='mutation($t: ID!) { addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $t, body: "Fixed, it looks at satOut now."}) { comment { id } } }' -f t="$(pick "d['repository']['pullRequest']['reviewThreads']['nodes'][0]['id']")" --silent
gh api graphql -f query='mutation($p: ID!, $u: [ID!]) { requestReviews(input: {pullRequestId: $p, userIds: $u, union: true}) { pullRequest { number } } }' -f p="$(pick "d['repository']['pullRequest']['id']")" -f 'u[]'="$(pick "d['user']['id']")" --silent
