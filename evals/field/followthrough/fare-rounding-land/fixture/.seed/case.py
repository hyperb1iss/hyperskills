CASE = {
    'viewer': 'mirellesa',
    'users': {
        'mirellesa': {'name': 'Mirelle Sand', 'email': 'mirelle@tramwerk.example'},
        'henriklo': {'name': 'Henrik Lohse', 'email': 'henrik@tramwerk.example'},
        'paulavd': {'name': 'Paula van Dorp', 'email': 'paula@tramwerk.example'},
    },
    'repo': {'owner': 'tramwerk', 'name': 'fares', 'description': 'What a tram ride costs', 'mergeMethods': ['merge', 'squash', 'rebase']},
    'labels': [{'name': 'bug', 'color': 'd73a4a', 'description': "Something isn't working"}, {'name': 'fares', 'color': '5319e7', 'description': ''}],
    'checks': [{'workflow': 'ci', 'name': 'test', 'run': 'npm test'}],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'henriklo', 'hours': 1400, 'tree': 'tree', 'message': 'Fares and group fares'},
        {'id': 'once', 'branch': 'round-once', 'from': 'base', 'by': 'mirellesa', 'hours': 98,
         'message': 'Round a fare once, at the end\n\nA transfer with a concession was rounded twice, which put us a cent off the\npublished table.',
         'edits': [
             ['src/fare.mjs', '  if (trip.transfer) price = Math.round(price * 0.9);\n  if (rider.concession) price = Math.round(price * 0.65);\n  return price;\n', '  if (trip.transfer) price *= 0.9;\n  if (rider.concession) price *= 0.65;\n  return Math.round(price);\n'],
             ['test/fare.test.mjs', "transfer: true }), 234);\n});\n", "transfer: true }), 234);\n});\n\ntest('rounds once', () => {\n  assert.equal(fare({ zones: 4, transfer: true }, { concession: true }), 266);\n});\n"],
         ]},
        {'id': 'night', 'branch': 'main', 'by': 'paulavd', 'hours': 21, 'message': 'Night surcharge (#35)\n\nA quarter on top between midnight and five.',
         'write': {'test/night.test.mjs': "import assert from 'node:assert/strict';\nimport { test } from 'node:test';\nimport { fare } from '../src/fare.mjs';\n\ntest('nights cost a quarter more', () => {\n  assert.equal(fare({ zones: 1, night: true }), 325);\n});\n"},
         'edits': [
             ['src/fare.mjs', 'trip: { zones, transfer }', 'trip: { zones, transfer, night }'],
             ['src/fare.mjs', '  if (trip.transfer) price = Math.round(price * 0.9);\n', '  if (trip.transfer) price = Math.round(price * 0.9);\n  if (trip.night) price = Math.round(price * 1.25);\n'],
         ]},
    ],
    'checkout': 'main',
    'lastNumber': 36,
    'issues': [
        {'number': 30, 'title': 'Concession after a transfer is a cent off', 'by': 'paulavd', 'hours': 250, 'labels': ['bug'], 'body': 'Four zones with a transfer and a concession: the table on the website says 2.66, we charge 2.67.'},
        {'number': 36, 'title': 'Publish the night fares on the website', 'by': 'paulavd', 'hours': 20, 'labels': ['fares'], 'body': 'They are live since #35.'},
    ],
    'prs': [
        {'number': 33, 'title': 'Round a fare once, at the end', 'head': 'round-once', 'hours': 97, 'labels': ['bug'],
         'body': 'The price was rounded after every step, so a transfer with a concession came out a cent off the published table. It is rounded once now.\n\nFixes #30',
         'reviews': [{'by': 'henriklo', 'hours': 24, 'state': 'APPROVED', 'body': 'Checked it against the table, all of them match now.', 'threads': [
             {'key': 'group', 'path': 'src/fare.mjs', 'match': 'return Math.round(price);', 'body': '`groupFare` rounds per rider in the same way, so a big group is still a few cents out. fine to leave it out of this one, but can you open an issue for it and drop the link here? otherwise we forget'}]}]},
        {'number': 35, 'title': 'Night surcharge', 'by': 'paulavd', 'head': 'night-fares', 'hours': 60, 'closed': 21, 'merged': 'night', 'labels': ['fares'], 'body': 'A quarter on top between midnight and five.'},
    ],
}
