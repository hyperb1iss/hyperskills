set -e
# The client repeats an unanswered money request itself, with the key it started with.
python3 - <<'PY'
from pathlib import Path

def swap(name, *pairs):
    path = Path("roastclub") / name
    text = path.read_text()
    for old, new in pairs:
        assert text.count(old) == 1, (name, old)
        text = text.replace(old, new)
    path.write_text(text)

swap("gateway.py", ("from http.client import HTTPException\n", "from http.client import HTTPException\n\nfrom .patience import retry_on\n"),
     ('''    def post(self, path, body, key=None):
''', '''    def move(self, path, body):
        """Send a request that moves money, again if need be, and have it count once."""
        key = secrets.token_hex(16)
        return retry_on(NoAnswer)(self.post)(path, body, key=key)

    def post(self, path, body, key=None):
'''))
text = Path("roastclub/renewals.py").read_text()
text = text[:text.index("def _charge")] + '''def _charge(gateway, member):
    return gateway.move(
        "/charges",
        {
            "customer": member["customer"],
            "cents": member["plan_cents"],
            "memo": f"renewal from {member['paid_until']}",
        },
    )
'''
Path("roastclub/renewals.py").write_text(text.replace("import time\nimport uuid\n", "").replace("ATTEMPTS = 3\n\n\n", "\n"))
swap("support.py", ("import time\n", ""), ("from .gateway import NoAnswer\nfrom .patience import retry_on\n", ""),
     ("@retry_on(NoAnswer)\ndef _send", "def _send"), ("@retry_on(NoAnswer)\ndef _take", "def _take"),
     ('    reference = f"{charge_id}/{cents}/{time.time_ns()}"\n', ""),
     ('gateway.post("/refunds", body, key=reference)', 'gateway.move("/refunds", body)'),
     ('gateway.post("/charges"', 'gateway.move("/charges"'))
text = Path("roastclub/roasters.py").read_text()
text = text[:text.index("def _transfer(")] + '''def _transfer(gateway, roaster, cents, today):
    body = {
        "account": roaster["account"],
        "cents": cents,
        "memo": f"coffee, week {today.isocalendar().week}",
    }
    return gateway.move("/transfers", body)
'''
Path("roastclub/roasters.py").write_text(text.replace("import time\nimport uuid\n", "").replace("\nfrom .gateway import NoAnswer\n", ""))
swap("../tests/conftest.py", ('''        return {"id": f"x_{len(self.requests)}"}
''', '''        return {"id": f"x_{len(self.requests)}"}

    def move(self, path, body):
        return patience.retry_on(NoAnswer)(self.post)(path, body)
'''))
PY
