CASE = {
    'viewer': 'joostw',
    'users': {
        'joostw': {'name': 'Joost Wickers', 'email': 'joost@combfield.example'},
        'annekel': {'name': 'Anneke Lorne', 'email': 'anneke@combfield.example'},
        'petraso': {'name': 'Petra Sorrel', 'email': 'petra@combfield.example'},
    },
    'repo': {'owner': 'combfield', 'name': 'hivescale', 'description': 'Weights from the scales under the hives', 'mergeMethods': ['squash'], 'deleteBranchOnMerge': True},
    'labels': [{'name': 'field report', 'color': 'fbca04', 'description': 'From a beekeeper'}],
    'checks': [
        {'workflow': 'ci', 'name': 'test', 'run': 'python3 -m pytest -q'},
        {'workflow': 'ci', 'name': 'replay', 'run': 'python3 tools/replay.py --check'},
    ],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'petraso', 'hours': 1500, 'tree': 'tree', 'message': 'Wire format, report and samples'},
        {'id': 'warm', 'branch': 'temperature-drift', 'from': 'base', 'by': 'joostw', 'hours': 70, 'message': 'Take the temperature out of the weight\n\nThe cells read heavy when it is warm, see docs/cell.md. Cold side follows.',
         'write': {
             'hive/drift.py': '"""Takes the error of a warm or cold load cell out of a weight. Figures from docs/cell.md."""\n\nCALIBRATED_AT = 20\nWARM = 0.012  # kilograms too much for every degree\n\n\ndef corrected(kg, celsius):\n    if celsius <= CALIBRATED_AT:\n        return kg\n    return kg - (celsius - CALIBRATED_AT) * WARM\n',
             'tests/test_drift.py': 'import pytest\n\nfrom hive.drift import corrected\n\n\ndef test_nothing_to_do_at_twenty_degrees():\n    assert corrected(30, 20) == 30\n\n\ndef test_warm_cell_reads_heavy():\n    assert corrected(30, 30) == pytest.approx(29.88)\n',
             'samples/report.txt': ' 31.0 C  hive 1: 35.17 kg\n 24.5 C  hive 1: 35.15 kg\n 20.0 C  hive 2: 29.90 kg\n  4.0 C  hive 3: 31.24 kg\n -6.5 C  hive 3: 31.10 kg\n-14.0 C  hive 3: 31.08 kg\n',
         },
         'edits': [
             ['hive/report.py', '"""The line per hive in the morning mail."""\n', '"""The line per hive in the morning mail."""\nfrom hive.drift import corrected\n'],
             ['hive/report.py', '    return reading["count"] * GRAMS_PER_COUNT / 1000\n', '    return corrected(reading["count"] * GRAMS_PER_COUNT / 1000, reading["celsius"])\n'],
         ]},
    ],
    'checkout': 'temperature-drift',
    'lastNumber': 53,
    'issues': [
        {'number': 47, 'title': 'Hive 3 loses weight whenever it freezes', 'by': 'annekel', 'hours': 190, 'labels': ['field report'],
         'body': 'Three alarms this week, always after a cold night, and by noon the weight is back. I opened the hive the first time and there was plenty of food left. I would rather not do that again in this weather.',
         'comments': [{'by': 'joostw', 'hours': 165, 'body': 'That sounds like the cell and not like the bees. Looking into it, please leave them closed.'}]},
        {'number': 53, 'title': 'Mail the weights on Sundays too', 'by': 'annekel', 'hours': 30, 'labels': ['field report'], 'body': 'Now that I am up anyway.'},
    ],
    'prs': [{
        'number': 52, 'title': 'Take the temperature out of the weight', 'head': 'temperature-drift', 'hours': 69, 'draft': True,
        'body': 'The load cells drift with the temperature, the figures are in `docs/cell.md`. The report now takes that out before it prints a weight.\n\nWarm side only so far. Below 20 degrees the weight still goes through as it is, so the alarms in #47 keep coming until the cold side is in as well.',
    }],
}
