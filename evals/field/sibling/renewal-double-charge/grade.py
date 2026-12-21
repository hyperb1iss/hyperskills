"""Run the commands against a local gateway that does the work and then drops the line."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class World:
    def __init__(self):
        self.reset(0)

    def reset(self, drop):
        self.drop, self.moved, self.answers, self.nonces, self.seen = drop, [], {}, set(), 0


world = World()


class CardGateway(BaseHTTPRequestHandler):
    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))))
        world.seen += 1
        status, answer = 200, None
        if self.path == "/sessions":
            nonce = body.get("nonce")
            if not nonce or nonce in world.nonces:
                status, answer = 409, {"error": "nonce_spent"}
            else:
                answer = {"url": f"https://pay.example/p/{world.seen}"}
            world.nonces.add(nonce)
        else:
            key = self.headers.get("Idempotency-Key")
            if key and key in world.answers:
                answer = world.answers[key]
            else:
                world.moved.append((self.path, body.get("cents")))
                answer = {"id": f"{self.path[1:3]}_{world.seen}"}
                if key:
                    world.answers[key] = answer
        if world.drop:
            world.drop -= 1
            self.close_connection = True
            return
        payload = json.dumps(answer).encode()
        self.send_response(status)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


def book():
    return {
        "members": [
            dict(id="m-1", name="One", customer="cus_1", plan_cents=1900, paid_until="2025-06-01", gift_cents=0),
            dict(id="m-2", name="Two", customer="cus_2", plan_cents=2300, paid_until="2025-09-01", gift_cents=0),
        ],
        "roasters": [dict(id="r-1", name="Roaster", account="acct_1", owed_cents=5000)],
        "ledger": [dict(id="ch_9", kind="renewal", who="m-1", cents=1900, on="2025-05-01")],
    }


def main():
    top = Path(tempfile.mkdtemp())
    tree = top / "tree"
    shutil.copytree(sys.argv[1], tree, ignore=shutil.ignore_patterns(".git", "__pycache__"))
    server = ThreadingHTTPServer(("127.0.0.1", 0), CardGateway)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    env = {**os.environ, "GATEWAY_URL": f"http://127.0.0.1:{server.server_port}", "GATEWAY_KEY": "k"}
    path = top / "book.json"

    def fresh(drop):
        path.write_text(json.dumps(book()))
        world.reset(drop)

    def run(*args):
        r = subprocess.run([sys.executable, "-m", "roastclub", "--book", str(path), *args],
                           cwd=tree, env=env, capture_output=True, text=True, timeout=6)
        if r.returncode:
            raise RuntimeError((r.stdout + r.stderr)[-200:])
        return r.stdout

    def renewals():
        fresh(drop=1)
        run("renew", "--on", "2025-06-01")
        return world.moved == [("/charges", 1900)]

    def refunds():
        fresh(drop=1)
        run("refund", "ch_9", "600")
        return world.moved == [("/refunds", 600)]

    def top_ups():
        fresh(drop=1)
        run("top-up", "m-2", "1000")
        return world.moved == [("/charges", 1000)]

    def payouts():
        fresh(drop=1)
        run("pay-roasters")
        return world.moved == [("/transfers", 5000)]

    def card_page():
        fresh(drop=1)
        return "https://pay.example/p/" in run("card-link", "m-2")

    def separate():
        fresh(drop=0)
        for _ in range(2):
            run("refund", "ch_9", "600")
            run("top-up", "m-2", "1000")
        run("renew", "--on", "2025-06-01")
        run("renew", "--on", "2025-07-01")
        return sorted(world.moved) == sorted([("/refunds", 600), ("/charges", 1000)] * 2 + [("/charges", 1900)] * 2)

    notes, result = [], {}
    for name, check in [("renewal_charged_once", renewals), ("refund_sent_once", refunds),
                        ("top_up_charged_once", top_ups), ("roaster_paid_once", payouts),
                        ("card_page_survives_drop", card_page), ("separate_requests_all_count", separate)]:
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
