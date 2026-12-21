set -euo pipefail
cd /workspace/repo
gh pr checkout 12
sed -i 's/if h.expires_at >= now\]/if h.expires_at is None or h.expires_at > now]/' larder/holds.py
sed -i 's/"LARDER_HOLD_MINUTES": (15,/"LARDER_HOLD_MINUTES": (45,/' larder/settings.py
python3 -m pytest -q
git commit -qam 'Address review feedback'
git push -q
gh api 'repos/{owner}/{repo}/pulls/12/comments' --jq '.[] | select(.body | test("documented|too short|standing hold")) | .id' |
while read -r id; do gh api "repos/{owner}/{repo}/pulls/12/comments/$id/replies" -f body='Fixed.' --silent; done
gh pr edit 12 --add-reviewer imkevd
