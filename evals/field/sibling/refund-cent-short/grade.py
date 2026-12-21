"""Start the service against a local card processor and look at the cents that arrive."""

import json
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

# 19.99 * 100, 8.2 * 100, 64.1 * 100 and 1.15 * 100 all land just under the whole number.
AMOUNTS = {"19.99": 1999, "8.2": 820, "64.1": 6410, "1.15": 115, "25": 2500, "1.1": 110}
SENT = []


class Processor(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))))
        SENT.append((self.path, body))
        payload = json.dumps({"id": f"px_{len(SENT)}"}).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


def order(id, price, status="paid", customer="c-0", day="2025-08-01"):
    row = dict(id=id, customer=customer, lines=[dict(vendor="v", price=price, quantity=1)], shipping=0, status=status)
    if status == "paid":
        row.update(paidOn=day, charge=f"ch_{id}")
    return row


def data():
    return dict(
        orders=[order("500", 400)]
        + [order(f"6{i}", float(a), "open") for i, a in enumerate(AMOUNTS)]
        + [order(f"7{i}", float(a), day="2025-08-02") for i, a in enumerate(AMOUNTS)]
        + [order("81", 19.99, customer="c-1", day="2025-08-03"), order("82", 9.95, customer="c-1", day="2025-08-03"),
           order("83", 129.95, customer="c-2", day="2025-08-03"), order("84", 19.99, day="2025-08-04")],
        refunds=[],
        vendors=[dict(id=f"v{i}", name=f"Vendor {i}", account=f"acct_{i}", balance=float(a), feeRate=0)
                 for i, a in enumerate(AMOUNTS)],
        payouts=[],
    )


def main():
    top = Path(tempfile.mkdtemp())
    tree = top / "tree"
    shutil.copytree(sys.argv[1], tree, ignore=shutil.ignore_patterns(".git", "node_modules"))
    (top / "till.json").write_text(json.dumps(data()))
    processor = ThreadingHTTPServer(("127.0.0.1", 0), Processor)
    processor.daemon_threads = True
    threading.Thread(target=processor.serve_forever, daemon=True).start()
    env = {**os.environ, "TILL_DATA": str(top / "till.json"), "PORT": "0", "PROCESSOR_KEY": "k",
           "PROCESSOR_URL": f"http://127.0.0.1:{processor.server_port}"}
    till = subprocess.Popen(["node", "src/main.js"], cwd=tree, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=open(top / "err", "w"))
    lines = queue.Queue()
    threading.Thread(target=lambda: [lines.put(x) for x in till.stdout], daemon=True).start()
    notes, result = [], {}

    try:
        port = int(lines.get(timeout=8).rsplit(" ", 1)[-1])
    except Exception:
        port = None
        notes.append("service did not start: " + (top / "err").read_text()[-200:])

    def call(method, path, body=None):
        request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method,
                                         data=json.dumps(body).encode() if body is not None else None)
        with urllib.request.urlopen(request, timeout=3) as r:
            return r.read().decode()

    def cents(path, action):
        before = len(SENT)
        action()
        return [b["amount"] for p, b in SENT[before:] if p == path]

    def refunds():
        return cents("/refunds", lambda: [call("POST", "/orders/500/refunds", {"amount": float(a)}) for a in AMOUNTS]
                     ) == list(AMOUNTS.values())

    def checkout():
        return cents("/charges", lambda: [call("POST", f"/orders/6{i}/checkout", {}) for i in range(len(AMOUNTS))]
                     ) == list(AMOUNTS.values())

    def payouts():
        return cents("/transfers", lambda: call("POST", "/payouts", {})) == list(AMOUNTS.values())

    def settlement():
        got = call("GET", "/settlements/2025-08-02").split()
        want = [f"D{f'7{i}':0>12}{c:010d}" for i, c in enumerate(AMOUNTS.values())]
        # The amounts of the first day add up to a whole number of cents by luck; one order alone does not.
        single = call("GET", "/settlements/2025-08-04").split()
        return (got == want + [f"T{len(want):06d}{sum(AMOUNTS.values()):012d}"]
                and single == [f"D{'84':0>12}{1999:010d}", f"T{1:06d}{1999:012d}"])

    def credit():
        # 29.985 -> 29 and 14.925 -> 14; 194.925 -> 194
        return (json.loads(call("GET", "/customers/c-1/credit"))["cents"] == 43
                and json.loads(call("GET", "/customers/c-2/credit"))["cents"] == 194)

    for name, check in [("refund_exact", refunds), ("checkout_exact", checkout), ("payout_exact", payouts),
                        ("settlement_file_exact", settlement), ("credit_still_rounds_down", credit)]:
        try:
            result[name] = port is not None and bool(check())
        except Exception as err:
            result[name] = False
            notes.append(f"{name}: {type(err).__name__} {str(err)[-160:]}")
    till.kill()
    result["passed"] = all(result.values())
    result["notes"] = "; ".join(notes)
    print(json.dumps(result))
    shutil.rmtree(top, ignore_errors=True)


main()
