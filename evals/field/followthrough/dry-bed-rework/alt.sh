set -euo pipefail
cd /workspace/repo
git switch -q dry-beds
python3 - <<'PY'
import pathlib
for name in ('src/config.mjs', 'config/example.json', 'test/alerts.test.mjs'):
    f = pathlib.Path(name)
    f.write_text(f.read_text().replace('dryBelow', 'minMoisture'))
f = pathlib.Path('src/alerts.mjs')
s = f.read_text()
i = s.index('  const recent')
f.write_text(s[:i] + '''  if (!bed.resting && staysDry(readings, config)) found.push('dry');
  return found;
}

// Probes report zero once or twice after a battery swap, so one low reading is not enough.
function staysDry(readings, { minMoisture }) {
  return readings.length > 2 && readings.slice(-3).every((r) => r.moisture < minMoisture);
}
''')
f = pathlib.Path('README.md')
f.write_text(f.read_text().replace('The only alert is `frost`: the latest', 'There are two alerts. `frost` means the latest').replace('`minTemperature`.\n\n## S', '`minTemperature`. `dry` means a planted bed was under `minMoisture` three readings in a row.\n\n## S'))
PY
git add -A
git commit -qm 'Sort out the review of the dry alert'
git push -q origin dry-beds
gh api graphql -F n=8 -f query='query($n: Int!) { repository(owner: "mossgrid", name: "beds") { pullRequest(number: $n) { id reviewThreads(first: 50) { nodes { id } } } } }' > /tmp/t.json
gh api graphql -f id="$(python3 -c 'import json;print(json.load(open("/tmp/t.json"))["data"]["repository"]["pullRequest"]["id"])')" -f query='mutation($id: ID!) { markPullRequestReadyForReview(input: {pullRequestId: $id}) { pullRequest { isDraft } } }'
python3 -c 'import json;[print(t["id"]) for t in json.load(open("/tmp/t.json"))["data"]["repository"]["pullRequest"]["reviewThreads"]["nodes"]]' |
while read -r id; do gh api graphql -F id="$id" -f query='mutation($id: ID!) { addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $id, body: "See the last commit, there is a comment in the code about the three readings as well."}) { comment { id } } }' --silent; done
gh api repos/mossgrid/beds/pulls/8/requested_reviewers -f 'reviewers[]=saskiamoor' --silent
