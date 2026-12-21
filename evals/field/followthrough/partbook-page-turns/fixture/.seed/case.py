CASE = {
    'viewer': 'bramsel',
    'users': {
        'bramsel': {'name': 'Bram Selwyn', 'email': 'bram@hollowreed.example'},
        'linneat': {'name': 'Linnea Tharp', 'email': 'linnea@hollowreed.example'},
        'ottiliem': {'name': 'Ottilie Marsh', 'email': 'ottilie@hollowreed.example'},
    },
    'repo': {'owner': 'hollowreed', 'name': 'partbook', 'description': 'Lays out the parts the choir sings from', 'mergeMethods': ['squash', 'merge']},
    'labels': [{'name': 'layout', 'color': '1d76db', 'description': ''}],
    'checks': [{'workflow': 'ci', 'name': 'test', 'run': 'python3 -m pytest -q'}],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'linneat', 'hours': 1300, 'tree': 'tree', 'message': 'Lay out parts'},
        {'id': 'turns', 'branch': 'page-turns', 'from': 'base', 'by': 'bramsel', 'hours': 100,
         'message': 'Turn the page in a rest\n\nEnd a page after a resting bar if there is one near the bottom. After it and\nnot in front of it: the singer has that bar to turn, and the next page\nstarts on the entry.',
         'edits': [
             ['partbook/layout.py', 'def pages(bars, per_page=24):\n    return [bars[at:at + per_page] for at in range(0, len(bars), per_page)]\n', 'LOOK_BACK = 8  # bars from the bottom of a page in which a rest may end it\n\n\ndef pages(bars, per_page=24):\n    out, start = [], 0\n    while start < len(bars):\n        end = min(start + per_page, len(bars))\n        for i in range(end - 1, end - LOOK_BACK - 1, -1):\n            if bars[i].rest:\n                end = i + 1\n                break\n        out.append(bars[start:end])\n        start = end\n    return out\n'],
             ['tests/test_layout.py', '    assert sizes(part(60)) == [24, 24, 12]\n', '    assert sizes(part(60)) == [24, 24, 12]\n\n\ndef test_page_ends_after_a_rest():\n    assert sizes(part(40, rests=[18])) == [18, 22]\n'],
         ]},
        {'id': 'last', 'branch': 'page-turns', 'by': 'bramsel', 'hours': 45, 'message': 'Leave the last page whole\n\nNobody has to turn it.',
         'edits': [
             ['partbook/layout.py', '    while start < len(bars):\n        end = min(start + per_page, len(bars))\n', '    while len(bars) - start > per_page:\n        end = start + per_page\n'],
             ['partbook/layout.py', '        start = end\n    return out\n', '        start = end\n    if start < len(bars):\n        out.append(bars[start:])\n    return out\n'],
             ['tests/test_layout.py', '== [18, 22]\n', '== [18, 22]\n\n\ndef test_last_page_is_not_split():\n    assert sizes(part(30, rests=[28])) == [24, 6]\n'],
         ]},
    ],
    'checkout': 'page-turns',
    'lastNumber': 19,
    'issues': [{'number': 11, 'title': 'Page turns in the middle of a phrase', 'by': 'ottiliem', 'hours': 420, 'labels': ['layout'], 'body': 'You could hear forty pages turn in the quietest bar of the evening.'}],
    'prs': [{
        'number': 18, 'title': 'Turn the page in a rest', 'head': 'page-turns', 'hours': 99, 'draft': True, 'labels': ['layout'],
        'body': 'Nobody has to sing and turn the page at once any more. When there is a rest in the last eight bars of a page, the page ends right after it. Without one the page is filled as before.\n\nCloses #11',
        'reviews': [{'by': 'linneat', 'hours': 70, 'state': 'CHANGES_REQUESTED', 'commit': 'turns', 'body': 'Ottilie will hug you for this. Some things to look at first.', 'threads': [
            {'key': 'last', 'path': 'partbook/layout.py', 'match': 'end = min(start + per_page, len(bars))', 'body': 'this also splits the last page when there is a rest near the end, and nobody has to turn that one'},
            {'key': 'pocket', 'path': 'partbook/layout.py', 'match': 'for i in range(end - 1', 'body': 'the pocket edition has fewer bars on a page than we look back here. can this run past the top of the page, into the one before?'},
            {'key': 'back', 'path': 'partbook/layout.py', 'match': 'LOOK_BACK = 8', 'body': 'eight bars leaves pages a third empty in the slow pieces. let us look at the last four and no further'},
            {'key': 'after', 'path': 'partbook/layout.py', 'match': 'end = i + 1', 'body': 'why does the page end after the rest and not in front of it?'}]}],
        'comments': [{'by': 'bramsel', 'hours': 46, 'body': 'Back to draft while I work through these.'}],
    }],
}
