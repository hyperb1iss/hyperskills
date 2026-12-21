set -euo pipefail
cd /workspace/repo
python3 - <<'PY'
import pathlib
f = pathlib.Path('src/pairing/pair.mjs')
f.write_text(f.read_text().replace('''// Who sits out when the number of players is odd.
''', '''// Who sits out when the number of players is odd: the lowest who has not yet,
// and the lowest of all once everybody has.
''').replace('return ranked.at(-1);', 'return ranked.findLast((player) => !player.satOut) ?? ranked.at(-1);'))
f = pathlib.Path('docs/pairing.md')
f.write_text(f.read_text() + '''
## sitter

`sitter(ranked)` picks who sits out: the lowest in the ranking who has not done so this season, or the lowest of all when everybody has.
''')
f = pathlib.Path('test/pairing.test.mjs')
f.write_text(f.read_text() + '''
test('nobody sits out twice before everybody has', () => {
  const some = [player('Ada', 1, 1500), player('Bo', 2, 1400), player('Di', 0, 1700, true)];
  assert.equal(pair(some).sitsOut, 'Ada');
  assert.equal(pair(some.map((p) => ({ ...p, satOut: true }))).sitsOut, 'Di');
});
''')
PY
npm test
node tools/docs.mjs
git commit -qam 'Nobody sits out twice until everybody has'
git push -q
gh pr checks 69
id=$(gh api 'repos/{owner}/{repo}/pulls/69/comments' --jq '.[0].id')
gh api "repos/{owner}/{repo}/pulls/69/comments/$id/replies" -f body='You are right. It goes up the ranking to the first who has not sat out yet, and starts over at the bottom when everybody has.' --silent
gh pr edit 69 --add-reviewer yevaks
gh pr comment 69 --body '@yevaks who sits out has changed since you approved (rule 3, see the thread), could you look at that part again?'
