CASE = {
    'viewer': 'dagfinno',
    'users': {
        'dagfinno': {'name': 'Dagfinn Oster', 'email': 'dagfinn@rookhollow.example'},
        'yevaks': {'name': 'Yeva Kast', 'email': 'yeva@rookhollow.example'},
        'corrinb': {'name': 'Corrin Bale', 'email': 'corrin@rookhollow.example'},
    },
    'repo': {'owner': 'rookhollow', 'name': 'clubnight', 'description': 'Pairings for the club evenings', 'mergeMethods': ['squash']},
    'labels': [{'name': 'pairing', 'color': '5319e7', 'description': ''}],
    'checks': [
        {'workflow': 'ci', 'name': 'test', 'run': 'npm test'},
        {'workflow': 'ci', 'name': 'docs', 'run': 'node tools/docs.mjs'},
    ],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'yevaks', 'hours': 1700, 'tree': 'tree', 'message': 'Ranking, pairing and the list for the door'},
        {'id': 'bye', 'branch': 'odd-evenings', 'from': 'base', 'by': 'dagfinno', 'hours': 60,
         'message': 'Pair an odd number of players\n\nThe pairing fell over when the number was odd. Now the lowest in the\nranking sits out and is printed at the bottom of the list.',
         'edits': [
             ['src/pairing/pair.mjs', 'export function pair(players) {\n  const playing = ranking(players);\n', '// Who sits out when the number of players is odd.\nexport function sitter(ranked) {\n  return ranked.at(-1);\n}\n\nexport function pair(players) {\n  const ranked = ranking(players);\n  const out = ranked.length % 2 ? sitter(ranked) : null;\n  const playing = ranked.filter((player) => player !== out);\n'],
             ['src/pairing/pair.mjs', '  return { boards };\n', '  return { boards, sitsOut: out?.name ?? null };\n'],
             ['src/door.mjs', "export function door({ boards }) {\n  return boards.map(([white, black], i) => `${i + 1}. ${white} - ${black}`).join('\\n');\n", "export function door({ boards, sitsOut }) {\n  const lines = boards.map(([white, black], i) => `${i + 1}. ${white} - ${black}`);\n  if (sitsOut) lines.push(`${sitsOut} sits out`);\n  return lines.join('\\n');\n"],
             ['docs/pairing.md', 'returns `{ boards }`, a list of two names per board.', 'returns `{ boards, sitsOut }`, a list of two names per board and the name of whoever sits out, or null.'],
             ['test/pairing.test.mjs', "[['Bo', 'Cy'], ['Ada', 'Di']]);\n});\n", "[['Bo', 'Cy'], ['Ada', 'Di']]);\n});\n\ntest('the lowest sits out when the number is odd', () => {\n  const { boards, sitsOut } = pair([player('Ada', 1, 1500), player('Bo', 2, 1400), player('Di', 0, 1700)]);\n  assert.deepEqual(boards, [['Bo', 'Ada']]);\n  assert.equal(sitsOut, 'Di');\n});\n"],
         ]},
    ],
    'checkout': 'odd-evenings',
    'lastNumber': 70,
    'issues': [{'number': 64, 'title': 'No list when an odd number of people turn up', 'by': 'corrinb', 'hours': 310, 'labels': ['pairing'], 'body': 'Had to do it by hand on the back of a beer mat.'}],
    'prs': [{
        'number': 69, 'title': 'Pair an odd number of players', 'head': 'odd-evenings', 'hours': 59, 'labels': ['pairing'],
        'body': 'When the number of players is odd, one of them sits out as in rule 3, and the list on the door says who.\n\nCloses #64',
        'reviews': [
            {'by': 'yevaks', 'hours': 34, 'state': 'APPROVED', 'body': 'Fine by me. No more beer mats.'},
            {'by': 'corrinb', 'hours': 4, 'state': 'COMMENTED', 'threads': [
                {'key': 'twice', 'path': 'src/pairing/pair.mjs', 'match': 'return ranked.at(-1);', 'body': 'whoever is at the bottom would sit out every single evening. rule 3 says not twice until everybody has, and `satOut` is right there on the player'}]},
        ],
    }],
}
