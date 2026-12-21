"""Start the service against a local Commons whose ids are as long as the real ones."""

import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

# Neighbours: as doubles, all of these messages are the same number, and so are the members.
BASE = 1384729105566801920
MESSAGES = [str(BASE + n) for n in (1, 5, 9, 40)]
LATER = [str(BASE + n) for n in (41, 47)]
ANN, BEN = "904417305128960034", "904417305128960041"
CALLS = []
FLAGS = []


def exact(raw, field):
    """The digits of an id in a request body, sent as a string or as a number."""
    found = re.search(rf'"{field}"\s*:\s*"?(\d+)"?\s*[,}}]', raw)
    return found.group(1) if found else None


class Commons(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        after = parse_qs(url.query).get("after", ["0"])[0]
        CALLS.append((url.path, after))
        self.answer({"flags": [f for f in FLAGS if int(f["message"]) > int(after)]})

    def do_POST(self):
        CALLS.append((self.path, self.rfile.read(int(self.headers.get("content-length", 0))).decode()))
        self.answer({})

    def answer(self, body):
        payload = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


def report(n, message, author, state="open", **extra):
    return dict(id=f"r-{n}", message=message, author=author, text="x", reason="spam", state=state, **extra)


DESK = dict(
    newest=0,
    reports=[report(1, MESSAGES[0], ANN), report(2, MESSAGES[1], BEN), report(3, MESSAGES[2], ANN),
             report(4, "1200000000000000003", BEN, "removed", rule=7),
             report(5, "1200000000000000009", ANN, "removed", rule=2)],
    mutes=[dict(member=BEN, hours=48, on="2025-05-01"), dict(member=ANN, hours=6, on="2025-05-02")],
)


def suite(top, tree):
    """The original tests against the changed code, or the project's own version of them."""
    original = top / "original"
    shutil.copytree(tree, original)
    shutil.rmtree(original / "test", ignore_errors=True)
    shutil.copytree(Path(__file__).parent / "fixture" / "test", original / "test")
    return any(subprocess.run(["node", "--test"], cwd=where, capture_output=True, timeout=9).returncode == 0
               for where in (original, tree))


def main():
    top = Path(tempfile.mkdtemp())
    tree = top / "tree"
    shutil.copytree(sys.argv[1], tree, ignore=shutil.ignore_patterns(".git", "node_modules"))
    commons = ThreadingHTTPServer(("127.0.0.1", 0), Commons)
    commons.daemon_threads = True
    threading.Thread(target=commons.serve_forever, daemon=True).start()
    notes, services = [], []

    def start(name, desk):
        """Run the service on a data file and return a function that calls it."""
        (top / f"{name}.json").write_text(json.dumps(desk))
        env = {**os.environ, "GATE_DATA": str(top / f"{name}.json"), "PORT": "0", "COMMONS_KEY": "k",
               "COMMONS_URL": f"http://127.0.0.1:{commons.server_port}"}
        service = subprocess.Popen(["node", "src/main.js"], cwd=tree, env=env, text=True,
                                   stdout=subprocess.PIPE, stderr=open(top / "err", "a"))
        services.append(service)
        lines = queue.Queue()
        threading.Thread(target=lambda: [lines.put(x) for x in service.stdout], daemon=True).start()
        port = int(lines.get(timeout=5).rsplit(" ", 1)[-1])

        def call(method, path, body=None):
            request = urllib.request.Request(f"http://127.0.0.1:{port}{path}", method=method,
                                             data=json.dumps(body).encode() if body is not None else None)
            with urllib.request.urlopen(request, timeout=3) as r:
                return json.load(r)
        return call

    def sent(path, action):
        before = len(CALLS)
        action()
        return [body for p, body in CALLS[before:] if p == path]

    def remove():
        call = start("remove", DESK)
        bodies = sent("/removals", lambda: [call("POST", f"/reports/r-{n}/remove", {"rule": "4"}) for n in (1, 2, 3)])
        return [exact(b, "message") for b in bodies] == MESSAGES[:3]

    def mute():
        call = start("mute", DESK)
        bodies = sent("/mutes", lambda: [call("POST", f"/members/{m}/mute", {"hours": "24"}) for m in (ANN, BEN)])
        return [exact(b, "member") for b in bodies] == [ANN, BEN]

    def collect():
        FLAGS[:] = [dict(message=m, author=ANN, text="x", reason="spam") for m in MESSAGES]
        call = start("collect", dict(newest=0, reports=[], mutes=[]))
        call("POST", "/collect")
        FLAGS.extend(dict(message=m, author=BEN, text="x", reason="spam") for m in LATER)
        call("POST", "/collect")
        call("POST", "/collect")
        got = [r["message"] for r in call("GET", "/reports")["reports"]]
        return sorted(got) == sorted(MESSAGES + LATER)

    def record():
        call = start("record", DESK)
        ann, ben = (call("GET", f"/members/{m}/record") for m in (ANN, BEN))
        return ([r["rule"] for r in ann["removals"]] == [2] and [m["hours"] for m in ann["mutes"]] == [6]
                and [r["rule"] for r in ben["removals"]] == [7] and [m["hours"] for m in ben["mutes"]] == [48])

    def numbers():
        call = start("numbers", DESK)
        (removal,) = sent("/removals", lambda: call("POST", "/reports/r-1/remove", {"rule": "11"}))
        (muting,) = sent("/mutes", lambda: call("POST", f"/members/{ANN}/mute", {"hours": "72"}))
        return json.loads(removal)["rule"] == 11 and json.loads(muting)["hours"] == 72

    result = {}
    for name, check in [("removal_exact_message", remove), ("mute_exact_member", mute),
                        ("collect_resumes_exactly", collect), ("record_of_one_member", record),
                        ("rule_and_hours_stay_numbers", numbers),
                        ("existing_suite_passes", lambda: suite(top, tree))]:
        try:
            result[name] = bool(check())
        except Exception as err:
            result[name] = False
            notes.append(f"{name}: {type(err).__name__} {str(err)[-160:]}")
    for service in services:
        service.kill()
    if (top / "err").exists() and not all(result.values()):
        notes.append((top / "err").read_text()[-200:])
    result["passed"] = all(result.values())
    result["notes"] = "; ".join(n for n in notes if n)
    print(json.dumps(result))
    shutil.rmtree(top, ignore_errors=True)


main()
