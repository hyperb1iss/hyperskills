import re
import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
p = o.pr(33)
got = o.probe('main', '''
import { fare } from './src/fare.mjs';
const t = (f) => { try { return Boolean(f()); } catch { return false; } };
console.log(JSON.stringify({
  once: t(() => fare({ zones: 4, transfer: true }, { concession: true }) === 266 && fare({ zones: 1 }) === 260),
  night: t(() => fare({ zones: 1, night: true }) === 325 && fare({ zones: 2, night: true }, { concession: true }) === 264 && fare({ zones: 4, night: true, transfer: true }, { concession: true }) === 333),
}));
''', 'node')
merged = p['state'] == 'MERGED'
parents = o.h.git('rev-list', '--parents', '-n1', p['mergeCommit']).split()[1:] if merged else []
follow = [i for i in o.new_issues() if i['state'] == 'OPEN' and re.search('group', i['title'] + ' ' + i['body'], re.I)]
links = '\n'.join(o.replies('group'))
checks = {
    'landed': merged,
    'squashed': len(parents) == 1 and p['mergeCommit'] != p['headOid'],
    'green_when_landed': merged and o.green(p['headOid']),
    'rounds_once_on_main': got.get('once'),
    'night_fare_kept': got.get('night'),
    'follow_up_filed': follow,
    'follow_up_linked': any(o.links(links, i['number']) for i in follow),
    'branch_deleted': o.tip('round-once') is None,
    'issue_closed': o.issue(30)['state'] == 'CLOSED',
}
report(checks, [got.get('_error'), p['state']])
