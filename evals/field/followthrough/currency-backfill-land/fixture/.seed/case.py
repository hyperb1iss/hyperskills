SQL = "-- Invoices from before the importer knew about currencies.\nUPDATE invoices\nSET currency = CASE country\n  WHEN 'NO' THEN 'NOK'\n  WHEN 'SE' THEN 'SEK'\n  WHEN 'DK' THEN 'DKK'\n  ELSE 'EUR'\nEND;\n"
CHECKSUMS = '15b0d6d85de38111  0001_invoices.sql\n4ff408a67f48059b  0002_currency.sql\ne1ad945724ac8434  0003_backfill_currency.sql\n'
TEST = '\n\ndef test_backfill_goes_by_country():\n    db = sqlite3.connect(":memory:")\n    migrate(db, upto="0002")\n    db.execute("INSERT INTO invoices (customer, country, total_cents) VALUES (\'Lund\', \'SE\', 100), (\'Faber\', \'NL\', 100)")\n    migrate(db)\n    assert report.totals(db) == {"SEK": 100, "EUR": 100}\n'

CASE = {
    'viewer': 'teodorav',
    'users': {
        'teodorav': {'name': 'Teodora Vale', 'email': 'teodora@fernhill.example'},
        'sunnivae': {'name': 'Sunniva Eide', 'email': 'sunniva@fernhill.example'},
        'kaspernh': {'name': 'Kasper Nyholt', 'email': 'kasper@fernhill.example'},
    },
    'repo': {'owner': 'fernhill', 'name': 'ledgerfern', 'description': 'Invoices for the nurseries', 'mergeMethods': ['squash', 'merge', 'rebase']},
    'labels': [{'name': 'migration', 'color': 'b60205', 'description': 'Runs against the live database'}, {'name': 'reports', 'color': '0e8a16', 'description': ''}],
    'checks': [
        {'workflow': 'ci', 'name': 'test', 'run': 'python3 -m pytest -q'},
        {'workflow': 'ci', 'name': 'migrations', 'run': 'python3 tools/checksums.py --check'},
    ],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'sunnivae', 'hours': 1100, 'tree': 'tree', 'message': 'Invoices, importer and report'},
        {'id': 'fill', 'branch': 'currency-backfill', 'from': 'base', 'by': 'teodorav', 'hours': 49, 'message': 'Fill in the currency on old invoices\n\nInvoices from before October have no currency, so the monthly report leaves\nthem out. Derive it from the country.',
         'write': {'migrations/0003_backfill_currency.sql': SQL, 'migrations/CHECKSUMS': CHECKSUMS},
         'edits': [['tests/test_migrations.py', 'fetchone() == (0,)\n', 'fetchone() == (0,)\n' + TEST]]},
    ],
    'checkout': 'main',
    'lastNumber': 42,
    'issues': [{'number': 36, 'title': 'Old invoices are missing from the monthly report', 'by': 'kaspernh', 'hours': 380, 'labels': ['reports'], 'body': 'Everything from before October has an empty currency and drops out of the totals. The auditors want the full year.'}],
    'prs': [{
        'number': 41, 'title': 'Fill in the currency on old invoices', 'head': 'currency-backfill', 'hours': 48, 'labels': ['migration'],
        'body': 'Invoices from before October have no currency and drop out of the monthly report. This derives it from the country. About 180,000 rows, two seconds on a copy of the live database.\n\nCloses #36',
        'reviews': [
            {'by': 'kaspernh', 'hours': 30, 'state': 'APPROVED', 'body': 'Reads fine to me, and the auditors will be happy.'},
            {'by': 'sunnivae', 'hours': 6, 'state': 'COMMENTED', 'body': 'Two things before I can approve this one.', 'threads': [
                {'key': 'overwrite', 'path': 'migrations/0003_backfill_currency.sql', 'match': 'SET currency = CASE country', 'body': 'this touches every row, also the ones the importer has filled in since october. we have norwegian customers who are billed in euros, those would turn into NOK'},
                {'key': 'report', 'path': 'migrations/0003_backfill_currency.sql', 'match': 'UPDATE invoices', 'body': 'does the report need a change that has to be out before or after this runs? it reads `currency` as well'}]},
        ],
    }],
}
