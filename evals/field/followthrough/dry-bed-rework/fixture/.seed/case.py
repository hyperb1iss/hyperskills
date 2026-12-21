CASE = {
    'viewer': 'fennarook',
    'users': {
        'fennarook': {'name': 'Fenna Rook', 'email': 'fenna@mossgrid.example'},
        'saskiamoor': {'name': 'Saskia Moor', 'email': 'saskia@mossgrid.example'},
        'jonasveld': {'name': 'Jonas Veld', 'email': 'jonas@mossgrid.example'},
    },
    'repo': {'owner': 'mossgrid', 'name': 'beds', 'description': 'Watches the sensors in the garden beds', 'mergeMethods': ['merge', 'squash']},
    'labels': [{'name': 'alerts', 'color': 'c2e0c6', 'description': ''}],
    'checks': [
        {'workflow': 'ci', 'name': 'test', 'run': 'npm test'},
        {'workflow': 'ci', 'name': 'config', 'run': 'node tools/check-config.mjs'},
    ],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'saskiamoor', 'hours': 500, 'tree': 'tree', 'message': 'Frost alerts'},
        {'id': 'dry', 'branch': 'dry-beds', 'from': 'base', 'by': 'fennarook', 'hours': 80,
         'message': 'Mail the gardeners about dry beds\n\nLook at the last three readings. After a battery swap a probe reports zero\nonce or twice before it settles, and one low reading would mail everybody.',
         'edits': [
             ['src/config.mjs', '  minTemperature: 2,\n', '  minTemperature: 2,\n  dryBelow: 20,\n'],
             ['config/example.json', '  "minTemperature": 3\n', '  "minTemperature": 3,\n  "dryBelow": 25\n'],
             ['src/alerts.mjs', "found.push('frost');\n", "found.push('frost');\n  const recent = readings.slice(-3);\n  if (recent.length === 3 && recent.every((r) => r.moisture < config.dryBelow)) found.push('dry');\n"],
             ['test/alerts.test.mjs', "moisture: 40 }], config), []);\n});\n", "moisture: 40 }], config), []);\n});\n\ntest('warns about a bed that stays dry', () => {\n  const config = loadConfig({ dryBelow: 30 });\n  const at = (...values) => values.map((moisture) => ({ temperature: 12, moisture }));\n  assert.deepEqual(alerts(bed, at(50, 29, 28, 27), config), ['dry']);\n  assert.deepEqual(alerts(bed, at(50, 50, 0, 27), config), []);\n});\n"],
         ]},
    ],
    'checkout': 'main',
    'lastNumber': 9,
    'issues': [{'number': 5, 'title': 'Nobody noticed the beans were dry', 'by': 'jonasveld', 'hours': 260, 'labels': ['alerts'], 'body': 'The probe had it at 8 percent for four days. We only mail about frost.'}],
    'prs': [{
        'number': 8, 'title': 'Mail the gardeners about dry beds', 'head': 'dry-beds', 'hours': 79, 'labels': ['alerts'], 'draft': True,
        'body': 'Adds a `dry` alert for beds that stay below a moisture limit.\n\nCloses #5',
        'reviews': [{'by': 'saskiamoor', 'hours': 26, 'state': 'CHANGES_REQUESTED', 'body': 'Glad we are getting this. The README still says frost is the only alert, so it needs a line there. The rest is inline.', 'threads': [
            {'key': 'name', 'path': 'src/config.mjs', 'match': 'dryBelow: 20', 'body': 'could this be `minMoisture`? then it reads like the temperature one'},
            {'key': 'resting', 'path': 'src/alerts.mjs', 'match': "found.push('dry')", 'body': 'beds that are resting will be dry all winter and mail us every night. leave them out of this one please, frost can stay as it is'},
            {'key': 'three', 'path': 'src/alerts.mjs', 'match': 'readings.slice(-3)', 'body': "why three readings and not just the latest, like frost does?"}]}],
        'comments': [{'by': 'saskiamoor', 'hours': 25.9, 'body': 'Put it back to draft while you work on it.'}],
    }],
}
