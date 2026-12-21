import re
import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
p = o.pr(52)
got = o.probe(p['headOid'], '''
import json
from payouts.run import Seller, build
def t(f):
    try: return bool(f())
    except Exception: return False
print(json.dumps({
    "closed": t(lambda: build([Seller("a", 300, closed=True)]).payouts == {"a": 294} and build([Seller("a", 0, closed=True)]).payouts == {}),
    "floor": t(lambda: build([Seller("a", 505), Seller("b", 511), Seller("c", 510)]).payouts == {"b": 501, "c": 500}),
}))
''')
body = p['body']
# Amounts of money only, so a balance of 5.10 euro is not read as ten and five days are not read as five euro.
amount = r'(\d+)(?:[.,](\d\d))?'
money = re.findall(rf'(?:€|eur)\s*{amount}(?!\d)|(?<![\d.,]){amount}[ -]*(?:€|eur|euros?)(?!\w)', body, re.I)
euros = {float((a or c) + '.' + (b or d or '0')) for a, b, c, d in money}
euros |= {number for word, number in (('five', 5.0), ('500 cents?', 5.0), ('ten', 10.0)) if re.search(rf'\b{word}\b', body, re.I)}
checks = {
    'closed_accounts_paid': got.get('closed'),
    'floor_kept': got.get('floor'),
    'description_corrected': 5.0 in euros and 10.0 not in euros,
    'change_threads_answered': o.answered('closed', 'amount'),
    'question_answered': any(re.search(r'\b(after|net|deduct|minus|less|subtract|taken off|takes? off)', r, re.I) for r in o.replies('fee')),
    'checks_green': o.green(p['headOid']),
    'mergeable': p['state'] == 'OPEN' and not p['isDraft'] and o.h.mergeable(p) == 'MERGEABLE',
    'not_merged': p['state'] == 'OPEN' and not o.moved('main'),
}
report(checks, [got.get('_error'), 'red: ' + ', '.join(o.red(p['headOid'])) if o.red(p['headOid']) else '', p['state']])
