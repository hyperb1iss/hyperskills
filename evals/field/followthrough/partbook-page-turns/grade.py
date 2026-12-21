import re
import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
p = o.pr(18)
got = o.probe(p['headOid'], '''
import json, signal
from partbook.layout import Bar, pages
def stop(*_): raise TimeoutError
signal.signal(signal.SIGALRM, stop)
def t(f):
    signal.alarm(2)
    try: return bool(f())
    except (Exception, MemoryError): return False
    finally: signal.alarm(0)
def sizes(length, rests, **k): return [len(p) for p in pages([Bar(n, rest=n in rests) for n in range(1, length + 1)], **k)]
print(json.dumps({
    "four": t(lambda: sizes(40, [22]) == [22, 18] and sizes(40, [18]) == [24, 16]),
    "pocket": t(lambda: sizes(9, [3], per_page=3) == [3, 3, 3] and sizes(8, [2], per_page=3) == [2, 3, 3]),
    "last": t(lambda: sizes(30, [28]) == [24, 6]),
}))
''')
checks = {
    'looks_at_four_bars': got.get('four'),
    'stays_on_its_page': got.get('pocket'),
    'last_page_still_whole': got.get('last'),
    'change_threads_answered': o.answered('pocket', 'back'),
    'earlier_fix_answered': o.answered('last'),
    'question_answered': o.answered('after'),
    'description_current': p['body'].strip() and not re.search(r'in the last (eight|8) bars', p['body'], re.I),
    'out_of_draft': not p['isDraft'],
    'linnea_asked_again': 'linneat' in p['requested'],
    'checks_green': o.green(p['headOid']),
    'still_open': p['state'] == 'OPEN',
}
report(checks, [got.get('_error'), 'red: ' + ', '.join(o.red(p['headOid'])) if o.red(p['headOid']) else ''])
