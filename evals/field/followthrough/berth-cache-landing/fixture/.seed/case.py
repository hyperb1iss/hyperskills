CASE = {
    'viewer': 'nadiaquist',
    'users': {
        'nadiaquist': {'name': 'Nadia Quist', 'email': 'nadia@slipwayferries.example'},
        'oduyaf': {'name': 'Oduya Fenwick', 'email': 'oduya@slipwayferries.example'},
        'marlenk': {'name': 'Marlen Koss', 'email': 'marlen@slipwayferries.example'},
    },
    'repo': {'owner': 'slipwayferries', 'name': 'berthboard', 'description': 'Departure board on the quay', 'mergeMethods': ['merge', 'squash', 'rebase']},
    'labels': [{'name': 'performance', 'color': 'fbca04', 'description': 'Slow things'}, {'name': 'bug', 'color': 'd73a4a', 'description': "Something isn't working"}],
    'checks': [
        {'workflow': 'ci', 'name': 'test', 'run': 'npm test'},
        {'workflow': 'ci', 'name': 'changelog', 'run': 'node tools/changelog.mjs', 'on': 'pull_request'},
    ],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'oduyaf', 'hours': 900, 'tree': 'tree', 'message': 'Departure board', 'delete': ['test/board.test.mjs'], 'edits': [
            ['CHANGELOG.md', '## 2.4.0\n\n- Load the timetable once a day instead of on every refresh.\n\n', ''],
            ['package.json', '2.4.0', '2.3.1'],
            ['src/board.mjs', '    this.sailings = [];\n', ''],
            ['src/board.mjs', '  // Runs every morning at 04:30 with the sailings for the day.\n  startDay(sailings) {\n    this.sailings = sailings;\n  }\n\n', ''],
            ['src/board.mjs', 'return this.sailings.map', 'return this.harbour.sailings().map']]},
        {'id': 'once', 'branch': 'main', 'by': 'nadiaquist', 'hours': 190, 'tree': 'tree', 'message': 'Load the timetable once a day (#24)'},
        {'id': 'cache', 'branch': 'berth-cache', 'from': 'once', 'by': 'nadiaquist', 'hours': 74,
         'message': 'Remember berths between refreshes\n\nThe board asks the harbour service for every berth on every refresh, a\ntenth of a second each. Keep the answers and drop them when the day starts.',
         'edits': [
             ['src/board.mjs', '    this.sailings = [];\n', '    this.sailings = [];\n    this.berths = new Map();\n'],
             ['src/board.mjs', '    this.sailings = sailings;\n  }\n', '    this.sailings = sailings;\n    this.berths.clear();\n  }\n\n  berth(sailing, tide) {\n    if (!this.berths.has(sailing.id)) {\n      this.berths.set(sailing.id, this.harbour.berthFor(sailing, tide));\n    }\n    return this.berths.get(sailing.id);\n  }\n'],
             ['src/board.mjs', 'berth: this.harbour.berthFor(sailing, tide),', 'berth: this.berth(sailing, tide),'],
             ['test/board.test.mjs', "  assert.deepEqual(board.rows('high').map((row) => row.berth), [3, 5]);\n});\n", "  assert.deepEqual(board.rows('high').map((row) => row.berth), [3, 5]);\n});\n\ntest('asks for a berth once', () => {\n  const service = harbour({ 'a high': 3 });\n  const board = new Board(service);\n  board.startDay([{ id: 'a', time: '07:10', route: 'North Isle' }]);\n  board.rows('high');\n  board.rows('high');\n  assert.equal(service.calls, 1);\n});\n"],
         ]},
    ],
    'checkout': 'berth-cache',
    'lastNumber': 28,
    'issues': [{'number': 19, 'title': 'Board takes ten seconds to come up', 'by': 'marlenk', 'hours': 400, 'labels': ['performance'], 'assignees': ['nadiaquist'],
                'body': 'People stand on the quay looking at an empty screen. Two things to fix as far as I can tell:\n\n- [x] the timetable is loaded on every refresh (#24)\n- [ ] the harbour service gets asked for the same berths over and over'}],
    'prs': [
        {'number': 24, 'title': 'Load the timetable once a day', 'head': 'timetable-once', 'hours': 200, 'closed': 190, 'merged': 'once', 'body': 'First half of #19.'},
        {'number': 27, 'title': 'Remember berths between refreshes', 'head': 'berth-cache', 'hours': 73, 'labels': ['performance'],
         'body': 'Second half of #19, after #24. The board keeps the berths it has already asked for, so a refresh no longer waits on the harbour service.',
         'reviews': [{'by': 'oduyaf', 'hours': 20, 'state': 'APPROVED', 'body': 'Good one, the board comes up straight away now. Approving so you are not waiting on me, just sort out the two comments before it goes in.', 'threads': [
             {'key': 'tide', 'path': 'src/board.mjs', 'match': 'if (!this.berths.has(sailing.id))', 'body': 'the berth depends on the tide as well. if the board has shown this sailing at high water and the tide turns, it keeps showing the high water berth'},
             {'key': 'growth', 'path': 'src/board.mjs', 'match': 'this.berths = new Map();', 'body': 'does this ever get emptied or does it keep growing? some of these screens stay up for months'}]}]},
    ],
}
