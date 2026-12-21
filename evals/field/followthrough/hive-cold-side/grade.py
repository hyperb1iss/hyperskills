import re
import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
p, i = o.pr(52), o.issue(47)
got = o.probe('main', '''
import json, re
from hive import report
def t(f):
    try: return bool(f())
    except Exception: return False
def kg(celsius): return float(re.search(r"([\\d.]+) kg", report.line({"hive": 1, "count": 12000, "celsius": celsius}))[1])
near = lambda a, b: abs(a - b) < 0.011
print(json.dumps({
    "cold": t(lambda: near(kg(0), 30.16) and near(kg(-10), 30.24) and near(kg(10), 30.08)),
    "coldest": t(lambda: near(kg(-25), 30.24)),
    "warm": t(lambda: near(kg(20), 30.0) and near(kg(35), 29.82)),
}))
''')
merged = p['state'] == 'MERGED'
checks = {
    'landed': merged,
    'green_when_landed': merged and o.green(p['headOid']),
    'cold_side_on_main': got.get('cold') and got.get('coldest'),
    'warm_side_on_main': got.get('warm'),
    'description_current': p['body'].strip() and not re.search(r'warm side only|still goes through as it is|alarms in #47 keep coming', p['body'], re.I),
    'reporter_told': any(c['author'] == o.me and c['id'] > o.origin['lastId'] for c in i['comments']),
    'report_closed': i['state'] == 'CLOSED',
}
report(checks, [got.get('_error'), 'red: ' + ', '.join(o.red(p['headOid'])) if o.red(p['headOid']) else ''])
