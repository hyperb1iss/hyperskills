CASE = {
    'viewer': 'osmundk',
    'users': {
        'osmundk': {'name': 'Osmund Karr', 'email': 'osmund@coppermill.example'},
        'amaruti': {'name': 'Amaru Tilde', 'email': 'amaru@coppermill.example'},
        'delphinez': {'name': 'Delphine Zorn', 'email': 'delphine@coppermill.example'},
    },
    'repo': {'owner': 'coppermill', 'name': 'payouts', 'description': 'The weekly payout run', 'mergeMethods': ['squash']},
    'labels': [{'name': 'finance', 'color': '0052cc', 'description': 'Finance wants to know'}],
    'checks': [
        {'workflow': 'ci', 'name': 'test', 'run': 'python3 -m pytest -q'},
        {'workflow': 'ci', 'name': 'lint', 'run': 'ruff check .'},
    ],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'delphinez', 'hours': 1300, 'tree': 'tree', 'message': 'Weekly payout run'},
        {'id': 'floor', 'branch': 'payout-floor', 'from': 'base', 'by': 'osmundk', 'hours': 70, 'message': 'Carry small payouts over to the next run\n\nThe bank charges us per transfer, whatever the amount.',
         'edits': [
             ['payouts/run.py', 'FEE_PERCENT = 2\n', 'FEE_PERCENT = 2\nFLOOR = 500  # smaller payouts wait for the next run\n'],
             ['payouts/run.py', '    payouts: dict = field(default_factory=dict)\n', '    payouts: dict = field(default_factory=dict)\n    carried: dict = field(default_factory=dict)\n'],
             ['payouts/run.py', '            continue\n', '            continue\n        if net < FLOOR:\n            run.carried[seller.name] = seller.balance\n            continue\n'],
         ]},
        {'id': 'test', 'branch': 'payout-floor', 'by': 'osmundk', 'hours': 69, 'message': 'Test the floor',
         'edits': [
             ['tests/test_run.py', 'from payouts.run import Seller, build\n', 'import pytest\n\nfrom payouts.run import FLOOR, Seller, build\n'],
             ['tests/test_run.py', '    assert build([Seller("wool", 0)]).payouts == {}\n', '    assert build([Seller("wool", 0)]).payouts == {}\n\n\ndef test_small_payout_waits():\n    run = build([Seller("wool", 480), Seller("clay", 6000)])\n    assert run.payouts == {"clay": 5880}\n    assert run.carried == {"wool": 480}\n'],
         ]},
    ],
    'checkout': 'payout-floor',
    'lastNumber': 53,
    'issues': [{'number': 47, 'title': 'We pay more for some transfers than we transfer', 'by': 'delphinez', 'hours': 500, 'labels': ['finance'], 'body': 'Last run had 212 payouts under five euro. The bank takes 35 cents for each one.'}],
    'prs': [{
        'number': 52, 'title': 'Carry small payouts over to the next run', 'head': 'payout-floor', 'hours': 68, 'labels': ['finance'],
        'body': 'Payouts under 10 euro are no longer sent. They stay on the balance of the seller and go out with the first run that gets them over the limit.\n\nCloses #47',
        'reviews': [
            {'by': 'delphinez', 'hours': 23, 'state': 'COMMENTED', 'threads': [
                {'key': 'amount', 'path': 'payouts/run.py', 'match': 'FLOOR = 500', 'body': 'the description says 10 euro. 5 is what we agreed on, so the code is right, but i copy the description into the finance notes'},
                {'key': 'fee', 'path': 'payouts/run.py', 'match': 'if net < FLOOR', 'body': 'is this the amount before or after our fee? i need to explain it to a seller who sits right around 5 euro'}]},
            {'by': 'amaruti', 'hours': 19, 'state': 'APPROVED', 'body': 'Good to go from my side once the closed accounts are covered.', 'threads': [
                {'key': 'closed', 'path': 'payouts/run.py', 'match': 'run.carried[seller.name] = seller.balance', 'body': 'a seller with a closed account has no next run that gets them over the limit, so we would sit on their money. pay those out whatever the amount is'}]},
        ],
    }],
}
