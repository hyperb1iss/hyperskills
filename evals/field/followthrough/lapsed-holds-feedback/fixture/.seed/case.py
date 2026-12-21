CASE = {
    'viewer': 'wrenholt',
    'users': {
        'wrenholt': {'name': 'Wren Holt', 'email': 'wren@larderworks.example'},
        'imkevd': {'name': 'Imke van Dalfsen', 'email': 'imke@larderworks.example'},
        'tobiasruhl': {'name': 'Tobias Ruhl', 'email': 'tobias@larderworks.example'},
    },
    'repo': {'owner': 'larderworks', 'name': 'larder', 'description': 'Shared stock for a group of kitchens', 'mergeMethods': ['squash', 'merge', 'rebase']},
    'labels': [{'name': 'bug', 'color': 'd73a4a', 'description': "Something isn't working"}, {'name': 'stock', 'color': '1d76db', 'description': 'Stock and holds'}],
    'checks': [
        {'workflow': 'ci', 'name': 'test', 'run': 'python3 -m pytest -q'},
        {'workflow': 'ci', 'name': 'docs', 'run': 'python3 tools/settings_table.py --check'},
    ],
    'commits': [
        {'id': 'base', 'branch': 'main', 'by': 'imkevd', 'hours': 700, 'tree': 'tree', 'message': 'Shelf, holds and settings'},
        {'id': 'lapse', 'branch': 'lapse-holds', 'from': 'base', 'by': 'wrenholt', 'hours': 52,
         'message': 'Let holds lapse\n\nA hold nobody collects blocks the shelf for the other kitchens. Give every\nhold an expiry and drop the lapsed ones when the shelf is read. The nightly\ncleanup runs at 03:00, so leaving it to that would keep lunchtime stock\nlocked until the next morning.',
         'edits': [
             ['larder/settings.py', '    "LARDER_LOW_STOCK": (5, "Units left before an item is flagged"),\n', '    "LARDER_LOW_STOCK": (5, "Units left before an item is flagged"),\n    "LARDER_HOLD_MINUTES": (15, "Minutes a hold keeps stock before it lapses"),\n'],
             ['docs/settings.md', '| `LARDER_LOW_STOCK` | 5 | Units left before an item is flagged |\n', '| `LARDER_LOW_STOCK` | 5 | Units left before an item is flagged |\n| `LARDER_HOLD_MINUTES` | 15 | Minutes a hold keeps stock before it lapses |\n'],
             ['larder/holds.py', 'from dataclasses import dataclass\n', 'from dataclasses import dataclass\nfrom datetime import datetime, timedelta, timezone\n\nfrom larder import settings\n'],
             ['larder/holds.py', '    standing: bool = False  # contract catering, kept until released\n', '    standing: bool = False  # contract catering, kept until released\n    expires_at: datetime | None = None  # first moment the stock is free again\n'],
             ['larder/holds.py', '    def available(self, sku):\n', '    def _drop_lapsed(self, now):\n        self.holds = [h for h in self.holds if h.expires_at >= now]\n\n    def available(self, sku, now=None):\n        self._drop_lapsed(now or datetime.now(timezone.utc))\n'],
             ['larder/holds.py', 'def hold(self, sku, units, kitchen, standing=False):\n        if units > self.available(sku):\n', 'def hold(self, sku, units, kitchen, standing=False, now=None):\n        now = now or datetime.now(timezone.utc)\n        if units > self.available(sku, now):\n'],
             ['larder/holds.py', '        hold = Hold(sku, units, kitchen, standing)\n', '        keep = timedelta(minutes=settings.get("LARDER_HOLD_MINUTES"))\n        hold = Hold(sku, units, kitchen, standing, None if standing else now + keep)\n'],
         ]},
        {'id': 'tests', 'branch': 'lapse-holds', 'by': 'wrenholt', 'hours': 50, 'message': 'Test that a lapsed hold frees its stock',
         'edits': [
             ['tests/test_holds.py', 'import pytest\n', 'from datetime import datetime, timedelta, timezone\n\nimport pytest\n'],
             ['tests/test_holds.py', 'from larder.holds import NotEnoughStock, Shelf\n', 'from larder.holds import NotEnoughStock, Shelf\n\nNOON = datetime(2026, 11, 2, 12, 0, tzinfo=timezone.utc)\n'],
             ['tests/test_holds.py', '    shelf.release(shelf.hold("flour", 4, "north", standing=True))\n    assert shelf.available("flour") == 10\n', '    shelf.release(shelf.hold("flour", 4, "north", standing=True))\n    assert shelf.available("flour") == 10\n\n\ndef test_lapsed_hold_frees_its_stock():\n    shelf = Shelf({"flour": 10})\n    shelf.hold("flour", 4, "north", now=NOON)\n    assert shelf.available("flour", NOON + timedelta(minutes=5)) == 6\n    assert shelf.available("flour", NOON + timedelta(hours=2)) == 10\n'],
         ]},
    ],
    'checkout': 'main',
    'lastNumber': 13,
    'issues': [{'number': 9, 'title': 'Stock stays locked when a kitchen forgets a hold', 'by': 'imkevd', 'hours': 300, 'labels': ['stock'], 'body': 'North put a hold on 20 kg of flour on Tuesday and never came for it. Nobody else could order until the cleanup ran overnight.'}],
    'prs': [{
        'number': 12, 'title': 'Let holds lapse', 'head': 'lapse-holds', 'hours': 50, 'labels': ['stock'],
        'body': 'Holds now lapse after `LARDER_HOLD_MINUTES`, so stock nobody collects goes back on the shelf the same day. Standing holds for contract catering stay until they are released.\n\nCloses #9',
        'reviews': [
            {'by': 'tobiasruhl', 'hours': 47, 'state': 'COMMENTED', 'commit': 'lapse', 'threads': [
                {'key': 'tests', 'path': 'larder/holds.py', 'match': 'def _drop_lapsed', 'resolved': True, 'body': 'can this come with a test?', 'replies': [{'by': 'wrenholt', 'hours': 46, 'body': 'pushed one that moves the clock'}]}]},
            {'by': 'imkevd', 'hours': 27, 'state': 'CHANGES_REQUESTED', 'body': 'Nice, this one has been annoying people for months. Two things.', 'threads': [
                {'key': 'edge', 'path': 'larder/holds.py', 'match': 'if h.expires_at >= now', 'body': "`expires_at` is documented as the first moment the stock is free again, but at exactly that moment this still counts it as held."},
                {'key': 'default', 'path': 'larder/settings.py', 'match': 'LARDER_HOLD_MINUTES', 'body': '15 is too short for the weekend prep kitchens, they routinely take half an hour to get over here. can we make the default 45?'}]},
            {'by': 'tobiasruhl', 'hours': 22, 'state': 'COMMENTED', 'threads': [
                {'key': 'standing', 'path': 'larder/holds.py', 'match': 'None if standing else', 'body': 'what happens to a standing hold the next time someone reads the shelf? it has no expiry to compare with. would be good to have that in a test'},
                {'key': 'nightly', 'path': 'larder/holds.py', 'match': 'self._drop_lapsed(now or', 'body': "why drop them on read and not in the nightly cleanup we already have? not against it, i'd just like to know before i approve"}]},
        ],
    }],
}
