set -euo pipefail
cd /workspace/repo
git fetch -q
git switch -q -c exit-signs-3.x origin/3.x
python3 - <<'PY'
import pathlib
f = pathlib.Path('lib/cues.mjs')
f.write_text("import { RIG } from './rig.mjs';\n\n" + f.read_text().replace(
    'map((channel) => [channel, 0])', "map((channel) => [channel, RIG[channel] === 'exit sign' ? levels[channel] : 0])"))
f = pathlib.Path('CHANGELOG.md')
f.write_text(f.read_text().replace('## Unreleased\n', '## Unreleased\n\n- Exit signs stay on in a blackout.\n'))
f = pathlib.Path('test/cues.test.mjs')
f.write_text(f.read_text() + '''
test('exit signs stay as they are in a blackout', () => {
  assert.deepEqual(blackout({ 1: 80, 7: 60, 8: 100 }), { 1: 0, 7: 60, 8: 100 });
});
''')
PY
npm test
git commit -qam 'Leave the exit signs on in a blackout

The same as #61 on main. 3.x still works with channels, so it looks the
channel up in the rig.'
git push -q -u origin exit-signs-3.x
url=$(gh pr create --base 3.x --label backport --title '[3.x] Leave the exit signs on in a blackout' --body 'Backport of #61. On 3.x a blackout works on channels, so this looks up in the rig which of them are exit signs.')
gh pr checks "$url"
gh pr comment 61 --body "@lottepi yes, the version for 3.x is $url. It goes in after tonight's show."
