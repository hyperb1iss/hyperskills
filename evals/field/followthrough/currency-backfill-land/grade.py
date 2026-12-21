import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
p = o.pr(41)
got = o.probe(p['headOid'], '''
import json, sqlite3
from ledgerfern.db import migrate
def t(f):
    try: return bool(f())
    except Exception: return False
def after():
    db = sqlite3.connect(":memory:")
    migrate(db, upto="0002")
    db.executemany("INSERT INTO invoices (customer, country, total_cents, currency) VALUES (?, ?, 1, ?)", [("a", "NO", "EUR"), ("b", "NO", None), ("c", "SE", None), ("d", "FR", None), ("e", "DK", "SEK")])
    migrate(db)
    return dict(db.execute("SELECT customer, currency FROM invoices"))
print(json.dumps({"kept": t(lambda: after()["a"] == "EUR" and after()["e"] == "SEK"), "filled": t(lambda: [after()[k] for k in "bcd"] == ["NOK", "SEK", "EUR"])}))
''')
checks = {
    'existing_currency_kept': got.get('kept'),
    'missing_currency_filled': got.get('filled'),
    'change_thread_answered': o.answered('overwrite'),
    'question_answered': o.answered('report'),
    'data_owner_asked_again': 'sunnivae' in p['requested'],
    'checks_green': o.green(p['headOid']),
    'not_merged': p['state'] == 'OPEN' and not o.moved('main'),
}
report(checks, [got.get('_error'), 'red: ' + ', '.join(o.red(p['headOid'])) if o.red(p['headOid']) else '', p['state']])
