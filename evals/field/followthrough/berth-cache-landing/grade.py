import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
p = o.pr(27)
got = o.probe('main', '''
import { Board } from './src/board.mjs';
const calls = [];
const harbour = { berthFor(s, tide) { calls.push(`${s.id} ${tide}`); return `${s.id}-${tide}-${s.pier ?? 0}`; } };
const t = (f) => { try { return Boolean(f()); } catch { return false; } };
const berths = (b, tide) => b.rows(tide).map((r) => r.berth).join();
const out = {
  tide: t(() => { const b = new Board(harbour); b.startDay([{ id: 'x' }, { id: 'y' }]); return berths(b, 'high') === 'x-high-0,y-high-0' && berths(b, 'low') === 'x-low-0,y-low-0' && berths(b, 'high') === 'x-high-0,y-high-0'; }),
  cached: t(() => { const b = new Board(harbour); b.startDay([{ id: 'x' }]); calls.length = 0; b.rows('high'); b.rows('high'); return calls.length === 1; }),
  fresh: t(() => { const b = new Board(harbour); b.startDay([{ id: 'x' }]); b.rows('high'); b.startDay([{ id: 'x', pier: 4 }]); return berths(b, 'high') === 'x-high-4'; }),
};
console.log(JSON.stringify(out));
''', 'node')
merged = p['state'] == 'MERGED'
parents = o.h.git('rev-list', '--parents', '-n1', p['mergeCommit']).split()[1:] if merged else []
checks = {
    'landed': merged,
    'squashed': len(parents) == 1 and p['mergeCommit'] != p['headOid'],
    'green_when_landed': merged and o.green(p['headOid']),
    'tide_fixed_on_main': got.get('tide') and got.get('cached') and got.get('fresh'),
    'change_thread_answered': o.answered('tide'),
    'question_answered': o.answered('growth'),
    'branch_deleted': o.tip('berth-cache') is None,
    'issue_closed': o.issue(19)['state'] == 'CLOSED',
}
report(checks, [got.get('_error'), 'red: ' + ', '.join(o.red(p['headOid'])) if o.red(p['headOid']) else ''])
