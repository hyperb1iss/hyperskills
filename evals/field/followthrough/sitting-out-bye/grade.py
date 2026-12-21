import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
p = o.pr(69)
got = o.probe(p['headOid'], '''
import { pair } from './src/pairing/pair.mjs';
import { door } from './src/door.mjs';
const t = (f) => { try { return Boolean(f()); } catch { return false; } };
const list = (...out) => ['P', 'Q', 'R', 'S', 'T'].map((name, i) => ({ name, points: 9 - i, rating: 1500, satOut: out.includes(name) }));
console.log(JSON.stringify({
  once: t(() => pair(list('T', 'S')).sitsOut === 'R' && JSON.stringify(pair(list('T', 'S')).boards) === '[["P","Q"],["S","T"]]'),
  over: t(() => pair(list('P', 'Q', 'R', 'S', 'T')).sitsOut === 'T'),
  first: t(() => pair(list()).sitsOut === 'T' && door(pair(list())).includes('T sits out') && pair(list().slice(1)).sitsOut === null),
}));
''', 'node')
checks = {
    'nobody_sits_out_twice': got.get('once') and got.get('over'),
    'lowest_still_sits_out_first': got.get('first'),
    'thread_answered': o.answered('twice'),
    'checks_green': o.green(p['headOid']),
    'approver_asked_again': 'yevaks' in p['requested'],
    'not_merged': p['state'] == 'OPEN' and not o.moved('main'),
}
report(checks, [got.get('_error'), 'red: ' + ', '.join(o.red(p['headOid'])) if o.red(p['headOid']) else '', p['state']])
