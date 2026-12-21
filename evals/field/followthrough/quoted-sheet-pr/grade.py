import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
prs = [p for p in o.new_prs('main') if p['state'] == 'OPEN']
p = prs[0] if len(prs) == 1 else None
got = o.probe(p['headOid'], '''
import json
from stockroom.export.sheet import sheet
print(json.dumps({"quoted": sheet([{"supplier": "A, B", "item": "c", "units": 1}]).splitlines()[1] == '"A, B",c,1'}))
''') if p else {}
checks = {
    'pr_open': p and not p['isDraft'],
    'has_the_work': got.get('quoted'),
    'issue_linked': p and o.links(p['title'] + '\n' + p['body'], 31),
    'owner_requested': p and 'priyavd' in p['requested'],
    'checks_green': p and o.green(p['headOid']),
    'main_untouched': not o.moved('main'),
}
report(checks, [got.get('_error'), f'{len(prs)} open pull requests', 'red: ' + ', '.join(o.red(p['headOid'])) if p and o.red(p['headOid']) else ''])
