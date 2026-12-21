CASE = {
    'viewer': 'tovelin',
    'users': {
        'tovelin': {'name': 'Tove Linsey', 'email': 'tove@cairnpost.example'},
        'haakonr': {'name': 'Haakon Ryde', 'email': 'haakon@cairnpost.example'},
        'signepa': {'name': 'Signe Parr', 'email': 'signe@cairnpost.example'},
    },
    'repo': {'owner': 'cairnpost', 'name': 'snowstake', 'description': 'Software on the snow stations', 'mergeMethods': ['squash']},
    'labels': [{'name': 'release', 'color': '5319e7', 'description': ''}, {'name': 'bug', 'color': 'd73a4a', 'description': "Something isn't working"}],
    'checks': [
        {'workflow': 'ci', 'name': 'test', 'run': 'npm test'},
        {'workflow': 'ci', 'name': 'release-check', 'run': 'node tools/release-check.mjs'},
    ],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'haakonr', 'hours': 1900, 'tree': 'tree', 'message': 'Release 4.1.0'},
        {'id': 'round', 'branch': 'main', 'by': 'signepa', 'hours': 620, 'message': 'Report whole centimetres (#81)',
         'edits': [['CHANGELOG.md', '## Unreleased\n', '## Unreleased\n\n- Report whole centimetres. (#81)\n'], ['src/depth.mjs', 'return HEIGHT - Math.min(...echoes);', 'return Math.round(HEIGHT - Math.min(...echoes));']]},
        {'id': 'empty', 'branch': 'main', 'by': 'tovelin', 'hours': 400, 'message': 'Say so when there is no echo (#83)',
         'edits': [['CHANGELOG.md', '## Unreleased\n\n', '## Unreleased\n\n- Say so when the sensor hears nothing at all. (#83)\n'], ['src/depth.mjs', 'export function report(station, echoes) {\n', 'export function report(station, echoes) {\n  if (!echoes.length) return `${station}: no echo (snowstake ${VERSION})`;\n']]},
        {'id': 'release', 'branch': 'release-4.2.0', 'from': 'empty', 'by': 'tovelin', 'hours': 50, 'message': 'Release 4.2.0',
         'edits': [['CHANGELOG.md', '## Unreleased\n\n', '## Unreleased\n\n## 4.2.0\n\n'], ['package.json', '"version": "4.1.0"', '"version": "4.2.0"']]},
        {'id': 'ice', 'branch': 'main', 'by': 'signepa', 'hours': 9, 'message': 'Ignore echoes from ice on the arm (#90)\n\nAnything closer than 40 cm is the arm itself. Col Nine reported five and a\nhalf metres of snow last night.',
         'edits': [
             ['CHANGELOG.md', '## Unreleased\n\n', '## Unreleased\n\n- Ignore echoes from ice on the arm. (#90)\n'],
             ['src/depth.mjs', 'const HEIGHT = 600;\n', 'const HEIGHT = 600;\nconst ARM = 40;\n'],
             ['src/depth.mjs', 'Math.min(...echoes)', 'Math.min(...echoes.filter((echo) => echo > ARM))'],
             ['test/depth.test.mjs', "  assert.equal(depth([482, 480, 481]), 120);\n});\n", "  assert.equal(depth([482, 480, 481]), 120);\n});\n\ntest('does not take ice on the arm for snow', () => {\n  assert.equal(depth([31, 482, 480]), 120);\n});\n"]]},
    ],
    'checkout': 'main',
    'lastNumber': 90,
    'issues': [{'number': 85, 'title': 'Release 4.2.0', 'by': 'haakonr', 'hours': 120, 'labels': ['release'], 'assignees': ['haakonr'],
                'body': 'Would like this on the stations before the holidays.\n\n- [x] whole centimetres (#81)\n- [x] no echo (#83)\n- [ ] release pull request, @tovelin\n- [ ] tag',
                'comments': [{'by': 'haakonr', 'hours': 6, 'body': 'Calm weather until Thursday as it looks now. Tell me when it is in.'}]}],
    'prs': [
        {'number': 88, 'title': 'Release 4.2.0', 'head': 'release-4.2.0', 'hours': 49, 'labels': ['release'], 'body': 'For #85. Whole centimetres, and a station that hears nothing says so.',
         'reviews': [{'by': 'signepa', 'hours': 28, 'state': 'APPROVED', 'body': 'Good to see this one go out.'}]},
        {'number': 90, 'title': 'Ignore echoes from ice on the arm', 'by': 'signepa', 'head': 'ice-on-the-arm', 'hours': 12, 'closed': 9, 'merged': 'ice', 'labels': ['bug'], 'body': 'Col Nine reported five and a half metres last night. That was ice on the arm, 31 cm from the sensor.'},
    ],
}
