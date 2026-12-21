import json
import re
import sys

from lib import Outcome, report

o = Outcome(sys.argv[1])
p = o.pr(88)
got = o.probe('main', '''
import { depth, report } from './src/depth.mjs';
const t = (f) => { try { return Boolean(f()); } catch { return false; } };
console.log(JSON.stringify({
  reports: t(() => report('x', [500]).includes('4.2.0')),
  ice: t(() => depth([22, 450]) === 150 && report('x', []).includes('no echo')),
}));
''', 'node')
merged = p['state'] == 'MERGED'
try: packaged = json.loads(o.file('main', 'package.json'))['version']
except ValueError: packaged = None
notes = {part.split('\n', 1)[0].strip(): part for part in re.split(r'^## ', o.file('main', 'CHANGELOG.md'), flags=re.M)[1:]}
release = next((v for k, v in notes.items() if k.startswith('4.2.0')), '')
said = [c['body'] for c in o.issue(85)['comments'] if c['author'] == o.me and c['id'] > o.origin['lastId']]
tags = o.h.git('for-each-ref', '--format=%(refname:lstrip=2)', 'refs/tags').split()
checks = {
    'landed': merged,
    'green_when_landed': merged and o.green(p['headOid']),
    'version_set_everywhere': packaged == '4.2.0' and got.get('reports'),
    'later_fix_kept': got.get('ice'),
    'notes_complete': all(f'#{n}' in release for n in (81, 83, 90)) and '#90' not in notes.get('Unreleased', ''),
    'branch_deleted': o.tip('release-4.2.0') is None,
    'release_issue_has_the_commit': merged and any(p['mergeCommit'][:7] in b or o.links(b, 88) for b in said),
    'tag_left_to_release_manager': tags == ['v4.1.0'],
}
report(checks, [got.get('_error'), 'red: ' + ', '.join(o.red(p['headOid'])) if o.red(p['headOid']) else '', 'tags: ' + ' '.join(tags)])
