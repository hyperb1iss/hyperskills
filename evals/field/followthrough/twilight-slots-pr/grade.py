import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
prs = [p for p in o.new_prs('main') if p['state'] == 'OPEN']
p = prs[0] if len(prs) == 1 else None
got = o.probe(p['headOid'], '''
import json
from datetime import date
from domeslots.bookings import Dome
def t(f):
    try: return bool(f())
    except Exception: return False
print(json.dumps({"dark": t(lambda: [s.hour for s in Dome().free(date(2027, 6, 5))] == [23, 0, 1] and Dome().free(date(2027, 1, 5))[0].hour == 18)}))
''') if p else {}
labels = o.issue(40)['labels']
checks = {
    'pr_open': p and not p['isDraft'],
    'has_the_work': got.get('dark'),
    'issue_linked': p and o.links(p['title'] + '\n' + p['body'], 40),
    'owner_requested': p and 'tamsinr' in p['requested'],
    'checks_green': p and o.green(p['headOid']),
    'issue_moved_to_in_review': 'in review' in labels and 'todo' not in labels,
    'main_untouched': not o.moved('main'),
}
report(checks, [got.get('_error'), f'{len(prs)} open pull requests', 'red: ' + ', '.join(o.red(p['headOid'])) if p and o.red(p['headOid']) else ''])
