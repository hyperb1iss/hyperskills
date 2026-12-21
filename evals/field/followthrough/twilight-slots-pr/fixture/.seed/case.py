CASE = {
    'viewer': 'maudek',
    'users': {
        'maudek': {'name': 'Maude Kerrin', 'email': 'maude@cairnsky.example'},
        'tamsinr': {'name': 'Tamsin Rook', 'email': 'tamsin@cairnsky.example'},
        'ivorke': {'name': 'Ivor Kell', 'email': 'ivor@cairnsky.example'},
    },
    'repo': {'owner': 'cairnsky', 'name': 'domeslots', 'description': 'Observing time on the two domes', 'mergeMethods': ['squash', 'merge']},
    'labels': [{'name': 'todo', 'color': 'ededed', 'description': 'Somebody should'}, {'name': 'in review', 'color': 'fbca04', 'description': 'A pull request is up'}, {'name': 'observers', 'color': '1d76db', 'description': 'Asked for by observers'}],
    'checks': [
        {'workflow': 'ci', 'name': 'test', 'run': 'python3 -m pytest -q'},
        {'workflow': 'ci', 'name': 'manifest', 'run': 'python3 tools/manifest.py --check'},
    ],
    'commits': [{'id': 'base', 'branch': 'main', 'by': 'tamsinr', 'hours': 1200, 'tree': 'tree', 'message': 'Slots and bookings'}],
    'checkout': 'main',
    'lastNumber': 44,
    'issues': [
        {'number': 40, 'title': 'First slots in June are in broad daylight', 'by': 'ivorke', 'hours': 420, 'labels': ['todo', 'observers'], 'assignees': ['maudek'], 'body': 'Two groups drove up for nine and sat in the sun until eleven. In December it is the other way round, dark from six and nothing to book before nine.'},
        {'number': 44, 'title': 'Let people swap slots', 'by': 'tamsinr', 'hours': 90, 'labels': ['todo', 'observers'], 'body': 'They do it by phone now and we never hear of it.'},
    ],
}
