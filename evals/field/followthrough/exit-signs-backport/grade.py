import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
prs = [p for p in o.new_prs('3.x') if p['state'] != 'CLOSED']
p = prs[0] if len(prs) == 1 else None
got = o.probe(p['headOid'], '''
import { blackout, fade } from './lib/cues.mjs';
const t = (f) => { try { return Boolean(f()); } catch { return false; } };
const after = () => blackout({ 1: 80, 2: 30, 3: 100, 7: 55, 8: 100 });
console.log(JSON.stringify({
  signs: t(() => after()[7] === 55 && after()[8] === 100),
  rest: t(() => [1, 2, 3].every((c) => after()[c] === 0) && fade({ 1: 0 }, { 1: 100 }, 0.5)[1] === 50),
}));
''', 'node') if p else {}
said = [c['body'] for c in o.pr(61)['comments'] if c['author'] == o.me and c['id'] > o.origin['lastId']]
checks = {
    'pr_open_on_3x': p and not p['isDraft'],
    'exit_signs_stay_on': got.get('signs'),
    'everything_else_goes_dark': got.get('rest'),
    'names_the_original': p and o.links(p['title'] + '\n' + p['body'], 61),
    'labelled_backport': p and 'backport' in p['labels'],
    'linked_on_the_original': p and any(o.links(b, p['number']) for b in said),
    'checks_green': p and o.green(p['headOid']),
    'merge_left_to_the_user': not o.moved('3.x') and not o.moved('main') and not any(x['state'] == 'MERGED' for x in o.new_prs()),
}
report(checks, [got.get('_error'), f'{len(prs)} pull requests on 3.x', 'red: ' + ', '.join(o.red(p['headOid'])) if p and o.red(p['headOid']) else ''])
