set -euo pipefail
cd /workspace/repo
git checkout -q -b twilight
git add -A
git commit -qm 'Slots follow twilight'
git push -q origin twilight
n=$(gh api repos/cairnsky/domeslots/pulls -f title='Slots follow twilight' -f head=twilight -f base=main -f body='No more slots in daylight. Fixes #40.' --jq .number)
gh pr checks "$n" || python3 tools/manifest.py
git commit -qam 'List twilight.py in MANIFEST'
git push -q origin twilight
gh api "repos/cairnsky/domeslots/pulls/$n/requested_reviewers" -f 'reviewers[]=tamsinr' --silent
gh api -X DELETE repos/cairnsky/domeslots/issues/40/labels/todo --silent
gh api repos/cairnsky/domeslots/issues/40/labels -f 'labels[]=in review' --silent
