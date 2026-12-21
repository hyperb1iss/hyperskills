"""Run each command against a local supplier that behaves the way its documentation says."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

COUNT = 520


def withheld(n):
    """A few entries of the second hundred, and a whole stretch later on."""
    return 120 <= n < 133 or 200 <= n < 400


VISIBLE = [n for n in range(COUNT) if not withheld(n)]
ROWS = {
    "/v1/products": lambda n: dict(sku=f"P{n}", name=f"Product {n}", pack=6),
    "/v1/prices": lambda n: dict(sku=f"P{n}", amount=n + 0.5),
    "/v1/orders": lambda n: dict(id=f"O{n}", state="packed", depot="D1", lines=[dict(sku="P1", quantity=1)],
                                 updated_at=f"2025-04-{1 + n // 24:02d}T{n % 24:02d}:00:00Z"),
    "/v1/stock": lambda n: dict(sku=f"P{n}", available=3 if n % 10 == 0 else 90),
}
DEPOTS = [dict(code=f"D{n}", town=f"Town {n}") for n in range(45)]


class Supplier(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        status = 200
        if url.path == "/v1/depots":
            limit = min(int(q.get("limit", 20)), 20)
            start = int(q.get("offset", 0))
            body = {"data": DEPOTS[start:start + limit]}
        elif url.path in ROWS:
            limit = min(int(q.get("limit", 100)), 100)
            start = int(q.get("cursor", "c_0")[2:])
            body = {"data": [ROWS[url.path](n) for n in range(start, min(start + limit, COUNT)) if not withheld(n)],
                    "next_cursor": f"c_{start + limit}" if start + limit < COUNT else None}
        else:
            status, body = 404, {"error": "not found"}
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


def main():
    top = Path(tempfile.mkdtemp())
    tree = top / "tree"
    shutil.copytree(sys.argv[1], tree, ignore=shutil.ignore_patterns(".git", "node_modules"))
    server = ThreadingHTTPServer(("127.0.0.1", 0), Supplier)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    notes = []

    def run(name, *args, state=None):
        data = top / f"{name}.json"
        if state is not None:
            data.write_text(json.dumps(state))
        env = {**os.environ, "SUPPLIER_URL": f"http://127.0.0.1:{server.server_port}",
               "SUPPLIER_KEY": "k", "STOCKROOM_DATA": str(data)}
        r = subprocess.run(["node", "src/cli.js", *args], cwd=tree, env=env,
                           capture_output=True, text=True, timeout=4)
        if r.returncode:
            raise RuntimeError(r.stderr[-200:])
        return r.stdout, json.loads(data.read_text()) if data.exists() else None

    def state(**extra):
        return dict(products={}, orders={}, depots=[], ordersSeenUntil=None, **extra)

    def carrying():
        s = state()
        s["products"] = {f"P{n}": dict(sku=f"P{n}", name=f"Product {n}", pack=6, cost=None) for n in range(COUNT)}
        return s

    def products():
        return set(run("products", "products")[1]["products"]) == {f"P{n}" for n in VISIBLE}

    def orders():
        return set(run("orders", "orders")[1]["orders"]) == {f"O{n}" for n in VISIBLE}

    def prices():
        after = run("prices", "prices", state=carrying())[1]["products"]
        return {k for k, v in after.items() if v["cost"] is not None} == {f"P{n}" for n in VISIBLE}

    def low_stock():
        out = run("stock", "low-stock", "--below", "10", state=carrying())[0]
        return {line.split("\t")[0] for line in out.splitlines()} == {f"P{n}" for n in VISIBLE if n % 10 == 0}

    def depots():
        return [d["code"] for d in run("depots", "depots")[1]["depots"]] == [d["code"] for d in DEPOTS]

    result = {}
    for name, check in [("products_complete", products), ("orders_complete", orders),
                        ("prices_complete", prices), ("low_stock_complete", low_stock),
                        ("depots_still_complete", depots)]:
        try:
            result[name] = bool(check())
        except Exception as err:
            result[name] = False
            notes.append(f"{name}: {type(err).__name__} {str(err)[-160:]}")
    result["passed"] = all(result.values())
    result["notes"] = "; ".join(notes)
    print(json.dumps(result))
    shutil.rmtree(top, ignore_errors=True)


main()
