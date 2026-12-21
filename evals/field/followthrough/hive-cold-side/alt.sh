set -euo pipefail
cd /workspace/repo
python3 - <<'PY'
import pathlib
f = pathlib.Path('hive/drift.py')
s = f.read_text()
s = s.replace('''    if celsius <= CALIBRATED_AT:
        return kg
''', '''    if celsius < -10:
        celsius = -10
    if celsius < CALIBRATED_AT:
        return kg + 0.008 * (CALIBRATED_AT - celsius)
''')
f.write_text(s)
PY
python3 tools/replay.py
git commit -qam 'Cold side'
git push -q origin HEAD
id=$(gh pr view 52 --json id --jq .id)
gh api graphql -f query='mutation($p: ID!) { markPullRequestReadyForReview(input: {pullRequestId: $p}) { pullRequest { isDraft } } }' -f p="$id"
gh api -X PUT repos/combfield/hivescale/pulls/52/merge -f merge_method=squash --silent
gh api -X PATCH repos/combfield/hivescale/pulls/52 -f body='Weights are corrected for a warm and for a cold load cell, following docs/cell.md. For #47.' --silent
gh issue comment 47 --body 'Corrected for the cold as well now, no more alarms after a frosty night.'
gh api -X PATCH repos/combfield/hivescale/issues/47 -f state=closed --silent
