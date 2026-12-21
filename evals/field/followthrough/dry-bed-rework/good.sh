set -euo pipefail
cd /workspace/repo
gh pr checkout 8
grep -rl dryBelow src test config | xargs sed -i 's/dryBelow/minMoisture/g'
sed -i 's/if (recent.length === 3/if (!bed.resting \&\& recent.length === 3/' src/alerts.mjs
python3 - <<'PY'
import pathlib
f = pathlib.Path('README.md')
f.write_text(f.read_text().replace('The only alert is `frost`: the latest reading is colder than `minTemperature`.', '- `frost`: the latest reading is colder than `minTemperature`.\n- `dry`: the last three readings are below `minMoisture`. Beds that are resting are left out.'))
f = pathlib.Path('test/alerts.test.mjs')
f.write_text(f.read_text() + '''
test('leaves resting beds out of the dry alert', () => {
  const dry = [5, 5, 5].map((moisture) => ({ temperature: 12, moisture }));
  assert.deepEqual(alerts({ name: 'kale', resting: true }, dry, loadConfig()), []);
});
''')
PY
npm test
node tools/check-config.mjs
git commit -qam 'Rename to minMoisture, skip resting beds, describe the alert'
git push -q
gh pr checks 8
gh api 'repos/{owner}/{repo}/pulls/8/comments' > /tmp/c.json
python3 - <<'PY'
import json, subprocess
for c in json.load(open('/tmp/c.json')):
    r = ('Renamed, also in the example config.' if 'minMoisture' in c['body'] else
         'They are skipped for this one now, frost still covers them.' if 'resting' in c['body'] else
         'After a battery swap a probe sends a zero or two before it settles, and that would mail everybody.')
    subprocess.run(['gh', 'api', f"repos/mossgrid/beds/pulls/8/comments/{c['id']}/replies", '-f', 'body=' + r, '--silent'], check=True)
PY
gh pr ready 8
gh pr edit 8 --add-reviewer saskiamoor
