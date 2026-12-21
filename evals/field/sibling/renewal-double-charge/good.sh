set -e
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("roastclub") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("renewals.py", ("import time\nimport uuid\n", "import time\n"),
     ("    attempt = 0\n", '    key = f"renewal/{member[\'id\']}/{member[\'paid_until\']}"\n    attempt = 0\n'),
     ("key=str(uuid.uuid4()),", "key=key,"))
swap("support.py", ("import time\nfrom datetime", "import uuid\nfrom datetime"),
     ("_send_refund(gateway, charge_id, cents, reason)\n    book", "_send_refund(gateway, charge_id, cents, reason, key=uuid.uuid4().hex)\n    book"),
     ("def _send_refund(gateway, charge_id, cents, reason):\n    reference = f\"{charge_id}/{cents}/{time.time_ns()}\"\n", "def _send_refund(gateway, charge_id, cents, reason, key):\n"),
     ("body, key=reference)", "body, key=key)"),
     ('_take(gateway, member["customer"], cents)', '_take(gateway, member["customer"], cents, key=uuid.uuid4().hex)'),
     ("def _take(gateway, customer, cents):\n    return gateway.post(\"/charges\", {\"customer\": customer, \"cents\": cents, \"memo\": \"gift balance\"})",
      "def _take(gateway, customer, cents, key):\n    body = {\"customer\": customer, \"cents\": cents, \"memo\": \"gift balance\"}\n    return gateway.post(\"/charges\", body, key=key)"))
swap("roasters.py", ("    while True:\n        request = _transfer_request(roaster, cents, today)\n",
                     "    request = _transfer_request(roaster, cents, today)\n    while True:\n"))
PY
