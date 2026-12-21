import json
import socketserver
import sys
import threading
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from benchline.cli import main  # noqa: E402


class Instrument(socketserver.ThreadingTCPServer):
    """Answers like the real ones. `answers` maps a command to something other than OK."""

    allow_reuse_address = True
    daemon_threads = True

    def __init__(self):
        super().__init__(("127.0.0.1", 0), _Line)
        self.answers = {"READ": "OK 0.5"}
        self.heard = []


class _Line(socketserver.StreamRequestHandler):
    def handle(self):
        line = self.rfile.readline().decode().strip()
        self.server.heard.append(line)
        answers = self.server.answers
        answer = answers.get(line) or answers.get(line.split()[0]) or "OK"
        self.wfile.write(f"{answer}\n".encode())


@pytest.fixture
def uv():
    with Instrument() as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        yield server
        server.shutdown()


@pytest.fixture
def bench(tmp_path, uv):
    state = {"instruments": {"uv-1": {"address": f"127.0.0.1:{uv.server_address[1]}"}}}
    (tmp_path / "bench.json").write_text(json.dumps(state))
    return tmp_path


@pytest.fixture
def run(bench, capsys):
    """Run a command; returns (exit code, what it printed)."""

    def run(*args):
        code = main(["--bench", str(bench), *args])
        out, err = capsys.readouterr()
        return code, (out + err).strip()

    return run


@pytest.fixture
def note(bench):
    """Write something into the state of uv-1, as another terminal would."""

    def note(**changes):
        path = bench / "bench.json"
        state = json.loads(path.read_text())
        state["instruments"]["uv-1"].update(changes)
        path.write_text(json.dumps(state))

    return note
