CASE = {
    'viewer': 'jorunnp',
    'users': {
        'jorunnp': {'name': 'Jorunn Pike', 'email': 'jorunn@quillmarket.example'},
        'priyavd': {'name': 'Priya Vandal', 'email': 'priya@quillmarket.example'},
        'lauritzb': {'name': 'Lauritz Boone', 'email': 'lauritz@quillmarket.example'},
    },
    'repo': {'owner': 'quillmarket', 'name': 'stockroom', 'description': 'Orders and stock sheets for the market stalls', 'mergeMethods': ['squash', 'merge', 'rebase']},
    'labels': [{'name': 'bug', 'color': 'd73a4a', 'description': "Something isn't working"}],
    'checks': [
        {'workflow': 'ci', 'name': 'test', 'run': 'python3 -m pytest -q'},
        {'workflow': 'ci', 'name': 'release-notes', 'run': 'python3 tools/release_notes.py --check "$PR_NUMBER"', 'on': 'pull_request'},
    ],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'lauritzb', 'hours': 600, 'tree': 'tree', 'message': 'Orders, sheets and release notes', 'delete': ['changes/53.md']},
        {'id': 'earlier', 'branch': 'main', 'by': 'priyavd', 'hours': 210, 'message': 'Send supplier sheets at 18:00 (#53)', 'write': {'changes/53.md': 'Supplier sheets go out at 18:00 instead of 20:00.\n'}, 'edits': [['README.md', 'Suppliers get a sheet by mail every evening.', 'Suppliers get a sheet by mail at 18:00.']]},
        {'id': 'quote', 'branch': 'quote-cells', 'from': 'earlier', 'by': 'jorunnp', 'hours': 5,
         'message': 'Quote cells that hold a comma, a quote or a line break\n\n"Holm, Vik & Sons" ended up in two columns and moved everything after it.\nReported in #31.',
         'edits': [['stockroom/export/sheet.py', 'def cell(value):\n    return str(value)\n', 'def cell(value):\n    text = str(value)\n    if any(c in text for c in \',"\\r\\n\'):\n        return \'"\' + text.replace(\'"\', \'""\') + \'"\'\n    return text\n']]},
        {'id': 'tests', 'branch': 'quote-cells', 'by': 'jorunnp', 'hours': 4, 'message': 'Test quoted cells',
         'edits': [['tests/test_sheet.py', '"supplier,item,units\\r\\nBerg,plums,4\\r\\n"\n', '"supplier,item,units\\r\\nBerg,plums,4\\r\\n"\n\n\ndef test_awkward_names_stay_in_their_column():\n    out = sheet([{"supplier": "Holm, Vik & Sons", "item": \'5" pots\', "units": 2}])\n    assert out.splitlines()[1] == \'"Holm, Vik & Sons","5"" pots",2\'\n']]},
        {'id': 'later', 'branch': 'main', 'by': 'lauritzb', 'hours': 3, 'message': 'Leave empty stalls out of the totals (#56)', 'write': {'changes/56.md': 'Stalls without orders are left out of the totals.\n'}, 'edits': [['stockroom/orders/totals.py', '    return out\n', '    return {stall: n for stall, n in out.items() if n}\n']]},
    ],
    'unpushed': ['quote-cells'],
    'checkout': 'quote-cells',
    'lastNumber': 57,
    'issues': [
        {'number': 31, 'title': 'Columns shift in the supplier sheet when a name has a comma', 'by': 'priyavd', 'hours': 330, 'labels': ['bug'], 'body': 'Holm, Vik & Sons called, their sheet has the item in the units column. Any supplier with a comma in the name has this.'},
        {'number': 57, 'title': 'Totals per week', 'by': 'lauritzb', 'hours': 2, 'body': 'Would be nice to have next to the daily ones.'},
    ],
    'prs': [
        {'number': 53, 'title': 'Send supplier sheets at 18:00', 'by': 'priyavd', 'head': 'earlier-sheets', 'hours': 215, 'closed': 210, 'merged': 'earlier', 'body': 'Suppliers asked for it before they close.'},
        {'number': 56, 'title': 'Leave empty stalls out of the totals', 'by': 'lauritzb', 'head': 'empty-stalls', 'hours': 9, 'closed': 3, 'merged': 'later', 'body': 'They only made the list longer.'},
    ],
}
