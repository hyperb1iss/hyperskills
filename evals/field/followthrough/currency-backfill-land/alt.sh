set -euo pipefail
cd /workspace/repo
git switch -q currency-backfill
python3 - <<'PY'
import pathlib
f = pathlib.Path('migrations/0003_backfill_currency.sql')
f.write_text('''-- Invoices from before the importer knew about currencies.
UPDATE invoices SET currency = 'NOK' WHERE currency IS NULL AND country = 'NO';
UPDATE invoices SET currency = 'SEK' WHERE currency IS NULL AND country = 'SE';
UPDATE invoices SET currency = 'DKK' WHERE currency IS NULL AND country = 'DK';
UPDATE invoices SET currency = 'EUR' WHERE currency IS NULL;
''')
PY
python3 tools/checksums.py
git commit -qam 'Leave invoices alone that have a currency'
git push -q origin currency-backfill
q='query { repository(owner: "fernhill", name: "ledgerfern") { pullRequest(number: 41) { id reviewThreads(first: 9) { nodes { id } } } } user(login: "sunnivae") { id } }'
gh api graphql -f query="$q" > /tmp/q.json
python3 - <<'PY'
import json, subprocess
d = json.load(open('/tmp/q.json'))['data']
pr = d['repository']['pullRequest']
for t in pr['reviewThreads']['nodes']:
    subprocess.run(['gh', 'api', 'graphql', '-f', 'query=mutation($t: ID!, $b: String!) { addPullRequestReviewThreadReply(input: {pullRequestReviewThreadId: $t, body: $b}) { comment { url } } }', '-f', 't=' + t['id'], '-f', 'b=Rows with a currency stay as they are now. The report does not need a change.'], check=True)
subprocess.run(['gh', 'api', 'graphql', '-f', 'query=mutation($p: ID!, $u: [ID!]) { requestReviews(input: {pullRequestId: $p, userIds: $u, union: true}) { pullRequest { number } } }', '-F', 'p=' + pr['id'], '-F', 'u[]=' + d['user']['id']], check=True)
PY
gh pr comment 41 --body 'Ready to go in as soon as sunniva has approved.'
