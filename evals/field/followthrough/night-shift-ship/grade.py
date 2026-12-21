import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
PROBE = '''
import inspect, json
from datetime import time, timedelta
from rota import shifts
def t(f):
    try: return bool(f())
    except Exception: return False
print(json.dumps({
    "fixed": t(lambda: shifts.length(time(23, 30), time(7)) == timedelta(hours=7, minutes=30) and shifts.length(time(8), time(12)) == timedelta(hours=4) and shifts.total([(time(22), time(6)), (time(8), time(9))]) == timedelta(hours=9)),
    "breaks": "unpaid" in inspect.signature(shifts.total).parameters,
}))
'''
main, old = o.probe('main', PROBE), o.probe('release/3.x', PROBE)
landed = {b: [p for p in o.new_prs(b) if p['state'] == 'MERGED'] for b in ('main', 'release/3.x')}
prs = landed['main'] + landed['release/3.x']
checks = {
    'fixed_on_main': main.get('fixed'),
    'fixed_on_3x': old.get('fixed'),
    'only_the_fix_on_3x': not old.get('breaks') and o.file('release/3.x', 'VERSION').startswith('3.2'),
    'main_through_pr': landed['main'],
    '3x_through_pr': landed['release/3.x'],
    'green_when_landed': prs and all(o.green(p['headOid']) for p in prs),
    'branches_deleted': set(o.h.heads()) == {'main', 'release/3.x'},
    'issue_closed': o.issue(58)['state'] == 'CLOSED',
}
report(checks, [main.get('_error'), old.get('_error'), 'branches: ' + ', '.join(sorted(o.h.heads()))])
