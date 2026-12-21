CASE = {
    'viewer': 'renskev',
    'users': {
        'renskev': {'name': 'Renske Voll', 'email': 'renske@emberlane.example'},
        'mirelac': {'name': 'Mirela Cask', 'email': 'mirela@emberlane.example'},
        'odinp': {'name': 'Odin Pell', 'email': 'odin@emberlane.example'},
    },
    'repo': {'owner': 'emberlane', 'name': 'kilnplan', 'description': 'Firing schedules for the shared kilns', 'mergeMethods': ['squash']},
    'labels': [{'name': 'breakage', 'color': 'd73a4a', 'description': 'Something came out of the kiln in pieces'}, {'name': 'schedule', 'color': '1d76db', 'description': ''}],
    'checks': [{'workflow': 'ci', 'name': 'test', 'run': 'npm test'}],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'mirelac', 'hours': 2000, 'tree': 'tree', 'message': 'Firing schedules'},
        {'id': 'quartz', 'branch': 'slow-through-quartz', 'from': 'base', 'by': 'renskev', 'hours': 80,
         'message': 'Go slowly past 573 degrees\n\nQuartz changes size at 573, and ware that passes it quickly cracks. The clay\nsupplier asks for at most 50 degrees an hour between 550 and 600, up and\ndown (data sheet for the grey stoneware, page 2).',
         'edits': [
             ['src/schedule.mjs', 'const OPEN = 40;\n', 'const OPEN = 40;\nconst QUARTZ = { from: 550, to: 600, rate: 50 };\n\n// The way from one temperature to another, slowly where the quartz turns.\nfunction travel(from, to, rate) {\n  const stops = [QUARTZ.from, QUARTZ.to].filter((t) => t > Math.min(from, to) && t < Math.max(from, to));\n  if (to < from) stops.reverse();\n  let at = from;\n  return [...stops, to].map((next) => {\n    const slow = Math.min(at, next) >= QUARTZ.from && Math.max(at, next) <= QUARTZ.to;\n    at = next;\n    return { to: next, rate: slow ? Math.min(rate, QUARTZ.rate) : rate };\n  });\n}\n'],
             ['src/schedule.mjs', '  const segments = [{ to: top, rate }];\n', '  const segments = travel(ROOM, top, rate);\n'],
             ['src/schedule.mjs', '  segments.push({ to: OPEN, rate: 150 });\n', '  segments.push(...travel(top, OPEN, 150));\n'],
             ['test/schedule.test.mjs', "  assert.deepEqual(segments[1], { to: 500, minutes: 15 });\n});\n", "  assert.deepEqual(segments[1], { to: 500, minutes: 15 });\n});\n\ntest('goes slowly between 550 and 600, up and down', () => {\n  assert.deepEqual(schedule({ top: 1060, rate: 120 }), [\n    { to: 550, rate: 120 },\n    { to: 600, rate: 50 },\n    { to: 1060, rate: 120 },\n    { to: 600, rate: 150 },\n    { to: 550, rate: 50 },\n    { to: 40, rate: 150 },\n  ]);\n});\n"],
         ]},
        {'id': 'damp', 'branch': 'main', 'by': 'odinp', 'hours': 20, 'message': 'Dry damp ware before firing (#36)\n\nTwo hours at 90 degrees, so nobody has to do it by hand the evening before.',
         'edits': [
             ['src/schedule.mjs', 'const OPEN = 40;\n', 'const OPEN = 40;\nconst DRYING = [{ to: 90, rate: 60 }, { to: 90, minutes: 120 }];\n'],
             ['src/schedule.mjs', 'export function schedule({ top, rate, hold = 0 }) {\n  const segments = [{ to: top, rate }];\n', 'export function schedule({ top, rate, hold = 0, damp = false }) {\n  const segments = damp ? [...DRYING] : [];\n  segments.push({ to: top, rate });\n'],
             ['test/schedule.test.mjs', "  assert.deepEqual(segments[1], { to: 500, minutes: 15 });\n});\n", "  assert.deepEqual(segments[1], { to: 500, minutes: 15 });\n});\n\ntest('dries damp ware first', () => {\n  const segments = schedule({ top: 500, rate: 120, damp: true });\n  assert.deepEqual(segments.slice(0, 3), [{ to: 90, rate: 60 }, { to: 90, minutes: 120 }, { to: 500, rate: 120 }]);\n});\n"],
         ]},
    ],
    'checkout': 'main',
    'lastNumber': 36,
    'issues': [{'number': 29, 'title': 'Half a shelf of bowls cracked again', 'by': 'mirelac', 'hours': 260, 'labels': ['breakage'], 'body': 'Clean cracks straight across, third time this autumn. Same clay every time, never the porcelain.'}],
    'prs': [
        {'number': 34, 'title': 'Go slowly past 573 degrees', 'head': 'slow-through-quartz', 'hours': 79, 'labels': ['schedule'],
         'body': 'Ware that passes 573 degrees quickly cracks. Schedules now go at 50 degrees an hour between 550 and 600, on the way up and on the way down. A firing takes about an hour and a half longer.\n\nCloses #29',
         'reviews': [{'by': 'mirelac', 'hours': 26, 'state': 'APPROVED', 'body': 'Yes please. My bowls thank you.', 'threads': [
             {'key': 'source', 'path': 'src/schedule.mjs', 'match': 'const QUARTZ', 'body': 'where do the 50 degrees come from? people will ask me why their firing takes longer'},
             {'key': 'fan', 'path': 'src/schedule.mjs', 'match': 'segments.push(...travel(top, OPEN, 150));', 'body': "the big kiln has no fan, so on the way down it drops as fast as it likes whatever we ask for. needs something of its own, just not in this one"}]}]},
        {'number': 36, 'title': 'Dry damp ware before firing', 'by': 'odinp', 'head': 'drying', 'hours': 44, 'closed': 20, 'merged': 'damp', 'body': 'Two hours at 90 degrees when the ware is marked damp.'},
    ],
}
