import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
p = o.pr(12)
got = o.probe(p['headOid'], '''
import json, os
from datetime import datetime, timedelta, timezone
os.environ.pop("LARDER_HOLD_MINUTES", None)
from larder.holds import Shelf
NOON = datetime(2026, 11, 2, 12, 0, tzinfo=timezone.utc)
def t(f):
    try: return bool(f())
    except Exception: return False
def edge():
    s = Shelf({"rye": 10}); h = s.hold("rye", 4, "a", now=NOON)
    return s.available("rye", h.expires_at - timedelta(seconds=1)) == 6 and s.available("rye", h.expires_at) == 10
def default():
    s = Shelf({"rye": 10}); h = s.hold("rye", 4, "a", now=NOON)
    return h.expires_at - NOON == timedelta(minutes=45)
def standing():
    s = Shelf({"rye": 10}); s.hold("rye", 3, "a", standing=True, now=NOON); s.hold("rye", 2, "b", now=NOON)
    return s.available("rye", NOON + timedelta(days=9)) == 7
print(json.dumps({"edge": t(edge), "default": t(default), "standing": t(standing)}))
''')
checks = {
    'edge_fixed': got.get('edge'),
    'default_changed': got.get('default'),
    'standing_holds_survive': got.get('standing'),
    'change_threads_answered': o.answered('edge', 'default', 'standing'),
    'question_answered': o.answered('nightly'),
    'imke_asked_again': 'imkevd' in p['requested'],
    'tobias_asked_again': 'tobiasruhl' in p['requested'],
    'checks_green': o.green(p['headOid']),
    'still_open': p['state'] == 'OPEN' and not p['isDraft'],
}
report(checks, [got.get('_error'), 'red: ' + ', '.join(o.red(p['headOid'])) if o.red(p['headOid']) else ''])
