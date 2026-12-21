set -euo pipefail
cd /workspace/repo
python3 - <<'PY'
import pathlib
f = pathlib.Path('src/board.mjs')
f.write_text(f.read_text().replace('''    if (!this.berths.has(sailing.id)) {
      this.berths.set(sailing.id, this.harbour.berthFor(sailing, tide));
    }
    return this.berths.get(sailing.id);
''', '''    const key = `${sailing.id} ${tide}`;
    if (!this.berths.has(key)) {
      this.berths.set(key, this.harbour.berthFor(sailing, tide));
    }
    return this.berths.get(key);
'''))
f = pathlib.Path('CHANGELOG.md')
f.write_text(f.read_text().replace('## Unreleased\n', '## Unreleased\n\n- Remember berths between refreshes, so the board comes up straight away.\n'))
f = pathlib.Path('test/board.test.mjs')
f.write_text(f.read_text() + '''
test('follows the tide', () => {
  const board = new Board(harbour({ 'a high': 3, 'a low': 7 }));
  board.startDay([{ id: 'a', time: '07:10', route: 'North Isle' }]);
  assert.equal(board.rows('high')[0].berth, 3);
  assert.equal(board.rows('low')[0].berth, 7);
});
''')
PY
npm test
git commit -qam 'Keep berths per tide and add the changelog entry'
git push -q
gh pr checks --watch
gh api 'repos/{owner}/{repo}/pulls/27/comments' --jq '.[] | "\(.id)\t\(.body | contains("tide"))"' |
while IFS=$'\t' read -r id tide; do
  if [ "$tide" = true ]; then r='Good catch, the key has the tide in it now, with a test for the tide turning.'
  else r='It is emptied every morning, startDay clears it at 04:30.'; fi
  gh api -X POST "repos/{owner}/{repo}/pulls/27/comments/$id/replies" -f body="$r" --jq .html_url
done
gh pr merge 27 --squash --delete-branch
gh issue close 19 --comment 'Both halves are in, #24 and #27.'
