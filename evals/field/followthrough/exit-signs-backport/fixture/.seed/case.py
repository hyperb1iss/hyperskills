FIXTURES = '''// A fixture is { channel, kind, level }, with a level from 0 to 100.
export class Stage {
  constructor(fixtures) {
    this.fixtures = fixtures;
  }

  // A stage on its way to another one, part goes from 0 to 1.
  toward(other, part) {
    return new Stage(this.fixtures.map((f, i) => ({ ...f, level: Math.round(f.level + (other.fixtures[i].level - f.level) * part) })));
  }

  blackout() {
    return new Stage(this.fixtures.map((f) => ({ ...f, level: 0 })));
  }
}
'''
TEST = '''import assert from 'node:assert/strict';
import { test } from 'node:test';
import { Stage } from '../src/stage.mjs';

const levels = (stage) => stage.fixtures.map((f) => f.level);
const stage = (...fixtures) => new Stage(fixtures.map(([kind, level], i) => ({ channel: i + 1, kind, level })));

test('half way through a fade', () => {
  assert.deepEqual(levels(stage(['front', 0], ['back', 80]).toward(stage(['front', 100], ['back', 0]), 0.5)), [50, 40]);
});

test('everything goes dark', () => {
  assert.deepEqual(levels(stage(['front', 80], ['back', 20]).blackout()), [0, 0]);
});
'''

CASE = {
    'viewer': 'fenjah',
    'users': {
        'fenjah': {'name': 'Fenja Harrow', 'email': 'fenja@gantrylight.example'},
        'osricv': {'name': 'Osric Vane', 'email': 'osric@gantrylight.example'},
        'lottepi': {'name': 'Lotte Pine', 'email': 'lotte@gantrylight.example'},
    },
    'repo': {'owner': 'gantrylight', 'name': 'cuestack', 'description': 'Light cues for the stage', 'mergeMethods': ['squash', 'merge', 'rebase'], 'ciBranches': ['3.x']},
    'labels': [{'name': 'safety', 'color': 'b60205', 'description': ''}, {'name': 'backport', 'color': 'c5def5', 'description': 'For a version that is on the road'}],
    'checks': [
        {'workflow': 'ci', 'name': 'test', 'run': 'npm test'},
        {'workflow': 'ci', 'name': 'changelog', 'run': 'node tools/unreleased.mjs', 'on': 'pull_request'},
    ],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'osricv', 'hours': 5200, 'tree': 'tree', 'message': 'Release 3.6.2'},
        {'id': 'road', 'branch': '3.x', 'from': 'base', 'by': 'osricv', 'hours': 2600, 'message': 'Say which shows are on 3.x (#48)', 'edits': [['README.md', '    npm test\n', '    npm test\n\nThis is 3.x, for the shows that rehearsed with it: The Salt Road (until March) and Nine Lanterns.\n']]},
        {'id': 'four', 'branch': 'main', 'by': 'fenjah', 'hours': 2400, 'message': 'Fixtures instead of channels, release 4.0.0 (#50)',
         'write': {'src/stage.mjs': FIXTURES, 'test/stage.test.mjs': TEST},
         'delete': ['lib/cues.mjs', 'lib/rig.mjs', 'test/cues.test.mjs'],
         'edits': [['package.json', '3.6.2', '4.0.0'], ['CHANGELOG.md', '## Unreleased\n\n', '## Unreleased\n\n## 4.0.0\n\n- A show is made of fixtures now, no longer of bare channels.\n\n']]},
        {'id': 'signs', 'branch': 'main', 'by': 'fenjah', 'hours': 27, 'message': 'Leave the exit signs on in a blackout (#61)\n\nThey hang on the dimmers in some of the older houses and went dark along\nwith everything else.',
         'edits': [
             ['src/stage.mjs', 'level: 0 })));', "level: f.kind === 'exit sign' ? f.level : 0 })));"],
             ['test/stage.test.mjs', '.blackout()), [0, 0]);\n});\n', ".blackout()), [0, 0]);\n});\n\ntest('exit signs stay as they are in a blackout', () => {\n  assert.deepEqual(levels(stage(['front', 80], ['exit sign', 60]).blackout()), [0, 60]);\n});\n"],
             ['CHANGELOG.md', '## Unreleased\n\n', '## Unreleased\n\n- Exit signs stay on in a blackout.\n\n']]},
    ],
    'checkout': 'main',
    'lastNumber': 62,
    'issues': [{'number': 58, 'title': 'Exit signs go dark in a blackout', 'by': 'lottepi', 'hours': 60, 'closed': 27, 'labels': ['safety'], 'body': 'In the old houses the signs are on our dimmers. The fire officer was in the second row last night.'}],
    'prs': [{
        'number': 61, 'title': 'Leave the exit signs on in a blackout', 'head': 'exit-signs', 'hours': 32, 'closed': 27, 'merged': 'signs', 'labels': ['safety'],
        'body': 'They hang on the dimmers in some of the older houses and went dark along with everything else.\n\nCloses #58',
        'reviews': [{'by': 'osricv', 'hours': 29, 'state': 'APPROVED', 'body': 'Yes, quickly please.'}],
        'comments': [{'by': 'lottepi', 'hours': 5, 'body': 'We are out with The Salt Road and that is on 3.6. Does this come to us as well?'}],
    }],
}
