CASE = {
    'viewer': 'wilmag',
    'users': {
        'wilmag': {'name': 'Wilma Grove', 'email': 'wilma@saltmarshfm.example'},
        'dagnyh': {'name': 'Dagny Holt', 'email': 'dagny@saltmarshfm.example'},
        'rubenso': {'name': 'Ruben Sorrel', 'email': 'ruben@saltmarshfm.example'},
    },
    'repo': {'owner': 'saltmarshfm', 'name': 'airtime', 'description': 'What is on air, for the site and the phone apps', 'mergeMethods': ['squash', 'merge', 'rebase']},
    'labels': [{'name': 'bug', 'color': 'd73a4a', 'description': "Something isn't working"}, {'name': 'feed change', 'color': 'fbca04', 'description': 'The apps have to follow'}, {'name': 'studio', 'color': '0e8a16', 'description': ''}],
    'checks': [{'workflow': 'ci', 'name': 'test', 'run': 'python3 -m pytest -q'}],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'dagnyh', 'hours': 1400, 'tree': 'tree', 'message': 'Feed with title and start'},
        {'id': 'ends', 'branch': 'show-ends', 'from': 'base', 'by': 'wilmag', 'hours': 55,
         'message': 'Put the end, the length and the host in the feed\n\nThe apps want to show what is on now and who is talking. The length is in\nthere on its own because the widget on the lock screen can print a number\nbut cannot work with dates.',
         'edits': [
             ['airtime/feed.py', '    starts = datetime.combine(day, show["from"])\n', '    starts = datetime.combine(day, show["from"])\n    ends = datetime.combine(day, show["to"])\n'],
             ['airtime/feed.py', '        "starts": starts.isoformat(),\n', '        "starts": starts.isoformat(),\n        "ends": ends.isoformat(),\n        "minutes": int((ends - starts).total_seconds() // 60),\n        "host": show.get("host"),\n'],
             ['docs/feed.md', 'Every show has a `title` and a time it `starts`.', 'Every show has a `title`, a time it `starts`, a time it `ends`, its length in `minutes` and a `host`.'],
             ['tests/test_feed.py', '                "starts": "2026-11-20T07:00:00",\n', '                "starts": "2026-11-20T07:00:00",\n                "ends": "2026-11-20T09:30:00",\n                "minutes": 150,\n                "host": "Pim",\n'],
         ]},
    ],
    'checkout': 'main',
    'lastNumber': 23,
    'issues': [{'number': 17, 'title': 'Show who is on air right now', 'by': 'rubenso', 'hours': 500, 'body': 'For the apps we would need to know when a show ends, and who is talking.'}],
    'prs': [{
        'number': 23, 'title': 'Put the end, the length and the host in the feed', 'head': 'show-ends', 'hours': 54,
        'body': 'So that the apps can show what is on now and who is talking.\n\nCloses #17',
        'comments': [
            {'by': 'airtime-bot', 'hours': 53.9, 'body': 'This changes what `airtime/feed.py` puts in the feed. Two things for that:\n\n- raise `FEED_VERSION`, or the apps go on showing the copy they have (docs/feed.md)\n- add the label `feed change`, the app team goes by that\n'},
            {'by': 'rubenso', 'hours': 31, 'body': 'Looks useful! Is `ends` in station time or in UTC? We have listeners abroad and have to convert it.'},
        ],
        'reviews': [{'by': 'dagnyh', 'hours': 21, 'state': 'CHANGES_REQUESTED', 'body': 'Almost there.', 'threads': [
            {'key': 'night', 'path': 'airtime/feed.py', 'match': 'ends = datetime.combine(day, show["to"])', 'body': 'the night show runs from 23:00 to 02:00, with this it ends before it has started'},
            {'key': 'host', 'path': 'airtime/feed.py', 'match': '"host": show.get("host")', 'body': 'the music at night has no host. older apps crash on a null, so leave the key out for those'},
            {'key': 'minutes', 'path': 'airtime/feed.py', 'match': '"minutes": int(', 'body': 'do we need this one? it follows from the other two'}]}],
    }],
}
