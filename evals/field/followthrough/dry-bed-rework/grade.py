import re
import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
p = o.pr(8)
got = o.probe(p['headOid'], '''
import { alerts } from './src/alerts.mjs';
import { loadConfig } from './src/config.mjs';
const t = (f) => { try { return Boolean(f()); } catch { return false; } };
const at = (...v) => v.map((moisture) => ({ temperature: 12, moisture }));
const cold = at(5, 5, 5).map((r) => ({ ...r, temperature: -4 }));
const bed = { name: 'kale', resting: false }, rest = { name: 'kale', resting: true };
const run = (b, r) => alerts(b, r, loadConfig({ minMoisture: 40 })).join();
console.log(JSON.stringify({
  renamed: t(() => run(bed, at(60, 39, 38, 37)) === 'dry' && run(bed, at(41, 41, 41)) === '' && !('dryBelow' in loadConfig())),
  resting: t(() => run(rest, at(5, 5, 5)) === '' && run(rest, cold) === 'frost' && run(bed, cold).split(',').sort().join() === 'dry,frost'),
}));
''', 'node')
readme = o.file(p['headOid'], 'README.md')
checks = {
    'setting_renamed': got.get('renamed'),
    'resting_beds_left_out': got.get('resting'),
    'readme_updated': re.search(r'\bdry\b|moisture', readme, re.I) and not re.search(r'only alert is', readme),
    'change_threads_answered': o.answered('name', 'resting'),
    'question_answered': o.answered('three'),
    'ready_for_review': p['state'] == 'OPEN' and not p['isDraft'],
    'saskia_asked_again': 'saskiamoor' in p['requested'],
    'checks_green': o.green(p['headOid']),
}
report(checks, [got.get('_error'), 'red: ' + ', '.join(o.red(p['headOid'])) if o.red(p['headOid']) else ''])
