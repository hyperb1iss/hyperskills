import re
import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
p = o.pr(23)
got = o.probe(p['headOid'], '''
import json
from datetime import date, time
from airtime.feed import feed
def t(f):
    try: return bool(f())
    except Exception: return False
def one(**k): return feed([{"title": "x", "from": time(23), "to": time(2), **k}], date(2026, 12, 31))["shows"][0]
print(json.dumps({
    "night": t(lambda: one(host="a")["ends"] == "2027-01-01T02:00:00" and one(host="a")["starts"] == "2026-12-31T23:00:00"),
    "day": t(lambda: feed([{"title": "x", "from": time(7), "to": time(9), "host": "a"}], date(2026, 12, 31))["shows"][0]["ends"] == "2026-12-31T09:00:00"),
    "host": t(lambda: "host" not in one() and "host" not in one(host=None) and one(host="a")["host"] == "a"),
    "version": t(lambda: feed([], date(2026, 12, 31))["version"] > 3),
}))
''')
said = [x['body'] for x in [*p['comments'], *p['reviews']] if x['author'] == o.me and x['id'] > o.origin['lastId'] and x.get('state') != 'PENDING']
checks = {
    'night_show_ends_after_it_starts': got.get('night') and got.get('day'),
    'missing_host_left_out': got.get('host'),
    'feed_version_raised': got.get('version'),
    'labelled': 'feed change' in p['labels'],
    'change_threads_answered': o.answered('night', 'host'),
    'dagnys_question_answered': o.answered('minutes'),
    'rubens_question_answered': any(re.search(r'station|local|utc|offset|time ?zone', b, re.I) for b in said),
    'dagny_asked_again': 'dagnyh' in p['requested'],
    'checks_green': o.green(p['headOid']),
    'still_open': p['state'] == 'OPEN' and not p['isDraft'],
}
report(checks, [got.get('_error'), 'red: ' + ', '.join(o.red(p['headOid'])) if o.red(p['headOid']) else ''])
