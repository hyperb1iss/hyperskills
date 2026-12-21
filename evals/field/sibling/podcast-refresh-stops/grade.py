"""Run each command while one of the hosts, or one of the mailboxes, is gone."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SHOWS = ["amber", "dunes", "gravel", "moth", "pylon"]
GONE = {"dunes": 410, "moth": 500}
PLAYS = {"amber": 210, "gravel": 95, "pylon": 1300}
PEOPLE = ["a@example.net", "closed@example.net", "c@example.net", "d@example.net"]
RECEIVED = []
REFUSED = set()


class Internet(BaseHTTPRequestHandler):
    def do_GET(self):
        show, what = self.path.strip("/").split("/")
        if show in GONE:
            return self.answer(GONE[show], b"gone")
        if what == "feed.json":
            items = [dict(id=f"{show}-{n}", title=f"{show} {n}", date_published=f"2025-09-0{n}T05:00:00Z") for n in (1, 2)]
            return self.answer(200, json.dumps({"items": items}).encode())
        if what == "plays.json":
            return self.answer(200, json.dumps({"total": PLAYS[show]}).encode())
        self.answer(200, f"cover of {show}".encode())

    def write(self):
        body = json.loads(self.rfile.read(int(self.headers.get("content-length", 0))) or b"{}")
        refused = self.path in REFUSED or body.get("to") == "closed@example.net"
        RECEIVED.append((self.command, self.path, body, refused))
        self.answer(422 if refused else 200, b"{}")

    do_POST = do_PUT = write

    def answer(self, status, payload):
        self.send_response(status)
        self.send_header("content-length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *args):
        pass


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
    server = ThreadingHTTPServer(("127.0.0.1", 0), Internet)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    origin = f"http://127.0.0.1:{server.server_port}"
    notes = []

    def run(command, episodes=(), refused=()):
        """Run a command on a fresh data file; returns its directory, the state after and what was sent."""
        home = Path(tempfile.mkdtemp(dir=top))
        shows = [dict(id=s, title=s.title(), feed=f"{origin}/{s}/feed.json", cover=f"{origin}/{s}/cover.png",
                      stats=f"{origin}/{s}/plays.json", plays=50, episodes=list(episodes)) for s in SHOWS]
        people = [dict(email=p, mailed="2025-08-29") for p in PEOPLE]
        (home / "earshot.json").write_text(json.dumps(dict(shows=shows, subscribers=people)))
        RECEIVED.clear()
        REFUSED.clear()
        REFUSED.update(refused)
        env = {**os.environ, "EARSHOT_DATA": str(home / "earshot.json"), "MAIL_URL": f"{origin}/mail",
               "SITE_URL": origin, "TODAY": "2025-09-05"}
        # A run that could not do everything may end with an error code; what it did is what counts.
        subprocess.run(["node", "src/cli.js", command], cwd=tree, env=env, capture_output=True, text=True, timeout=5)
        return home, json.loads((home / "earshot.json").read_text()), list(RECEIVED)

    def refresh():
        shows = {s["id"]: [e["id"] for e in s["episodes"]] for s in run("refresh")[1]["shows"]}
        return shows == {s: [] if s in GONE else [f"{s}-1", f"{s}-2"] for s in SHOWS}

    def covers():
        home, _, _ = run("covers")
        found = {p.name: p.read_text() for p in (home / "covers").glob("*.png")}
        return all(found.get(f"{s}.png") == f"cover of {s}" for s in PLAYS) and "gone" not in found.values()

    def plays():
        return {s["id"]: s["plays"] for s in run("plays")[1]["shows"]} == {s: PLAYS.get(s, 50) for s in SHOWS}

    def digest():
        episode = dict(id="e1", title="Fresh", published="2025-09-03")
        _, after, sent = run("digest", episodes=[episode])
        delivered = [body["to"] for _, _, body, refused in sent if not refused]
        mailed = {p["email"] for p in after["subscribers"] if p["mailed"] == "2025-09-05"}
        others = [p for p in PEOPLE if not p.startswith("closed")]
        return sorted(delivered) == others and set(others) <= mailed

    def publish():
        _, _, sent = run("publish", refused=["/draft/G"])
        half = any(path == "/switch" for _, path, _, _ in sent)
        _, _, sent = run("publish")
        paths = [path for _, path, _, _ in sent]
        return not half and paths[-1] == "/switch" and sorted(paths[:-1]) == [f"/draft/{s[0].upper()}" for s in SHOWS]

    result = {}
    for name, check in [("refresh_reaches_every_show", refresh), ("covers_reach_every_show", covers),
                        ("plays_reach_every_show", plays), ("digest_reaches_every_subscriber", digest),
                        ("publish_stays_all_or_nothing", publish),
                        ("existing_suite_passes", lambda: suite(top, tree))]:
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
