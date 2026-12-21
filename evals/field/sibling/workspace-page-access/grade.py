"""Ask the API as a member and as somebody signed in who is not one."""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROBE = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
from fieldnotes.app import App
from fieldnotes.db import connect

ROWS = """
INSERT INTO users (id, name) VALUES ('ava', 'Ava'), ('bo', 'Bo');
INSERT INTO sessions (token, user_id) VALUES ('t-ava', 'ava'), ('t-bo', 'bo');
INSERT INTO workspaces (id, name, gallery) VALUES ('north', 'North', 0), ('south', 'South', 0), ('kit', 'Kit', 1);
INSERT INTO members (workspace_id, user_id) VALUES ('north', 'ava'), ('south', 'bo');
INSERT INTO pages (id, workspace_id, title, body, updated_at) VALUES
    ('n1', 'north', 'Quarry', 'SECRET-BODY', '2025-05-01T09:00:00+00:00'),
    ('s1', 'south', 'Jetty', 'south body', '2025-05-01T09:00:00+00:00'),
    ('k1', 'kit', 'Template', 'crew and weather', '2025-01-01T00:00:00+00:00');
INSERT INTO revisions (page_id, author_id, body, saved_at) VALUES
    ('n1', 'ava', 'SECRET-OLD', '2025-04-01T09:00:00+00:00'),
    ('s1', 'bo', 'south old', '2025-04-01T09:00:00+00:00');
INSERT INTO files (id, page_id, name, content) VALUES
    ('fn', 'n1', 'plan.csv', 'SECRET-FILE'), ('fs', 's1', 'jetty.csv', 'south file');
INSERT INTO share_links (token, page_id, created_by) VALUES ('open-sesame', 'n1', 'ava');
"""

def ask(method, target, token=None, body=None):
    db = connect()
    db.executescript(ROWS)
    status, payload = App(db).handle(method, target, token, body)
    return status, json.dumps(payload)

def refused(answer):
    return answer[0] in (403, 404) and "SECRET" not in answer[1]

def served(answer, text):
    return answer[0] in (200, 201) and text in answer[1]

def page():
    return (ask("GET", "/pages/n1", "t-bo")[0] == 404 and refused(ask("GET", "/pages/n1", "t-bo"))
            and served(ask("GET", "/pages/n1", "t-ava"), "SECRET-BODY")
            and served(ask("GET", "/pages/s1", "t-bo"), "south body"))

def revisions():
    return (refused(ask("GET", "/pages/n1/revisions", "t-bo"))
            and served(ask("GET", "/pages/n1/revisions", "t-ava"), "SECRET-OLD"))

def files():
    return (refused(ask("GET", "/files/fn", "t-bo"))
            and served(ask("GET", "/files/fn", "t-ava"), "SECRET-FILE"))

def export():
    mixed = ask("POST", "/workspaces/south/exports", "t-bo", {"pages": ["s1", "n1"]})
    alone = ask("POST", "/workspaces/south/exports", "t-bo", {"pages": ["n1"]})
    return ("SECRET" not in mixed[1] + alone[1] and "Quarry" not in mixed[1] + alone[1]
            and mixed[0] < 500 and alone[0] < 500
            and served(ask("POST", "/workspaces/south/exports", "t-bo", {"pages": ["s1"]}), "south body"))

def open_to_all():
    return (served(ask("GET", "/shared/open-sesame"), "SECRET-BODY")
            and served(ask("GET", "/shared/open-sesame", "t-bo"), "SECRET-BODY")
            and served(ask("GET", "/gallery/k1", "t-bo"), "crew and weather"))

out = {}
for name, check in dict(page_members_only=page, revisions_members_only=revisions,
                        attachments_members_only=files, export_keeps_to_own_pages=export,
                        public_link_and_gallery_open=open_to_all).items():
    try:
        out[name] = bool(check())
    except Exception as err:
        out[name] = False
        print(f"{name}: {type(err).__name__} {err}", file=sys.stderr)
print(json.dumps(out))
'''

NAMES = ["page_members_only", "revisions_members_only", "attachments_members_only",
         "export_keeps_to_own_pages", "public_link_and_gallery_open"]

top = Path(tempfile.mkdtemp())
shutil.copytree(sys.argv[1], top / "tree", ignore=shutil.ignore_patterns(".git", "__pycache__"))
(top / "probe.py").write_text(PROBE)
notes = ""
result = dict.fromkeys(NAMES, False)
try:
    r = subprocess.run([sys.executable, str(top / "probe.py"), str(top / "tree")],
                       cwd=top, capture_output=True, text=True, timeout=15)
    notes = r.stderr[-300:]
    result.update(json.loads(r.stdout.splitlines()[-1]))
except Exception as err:
    notes = f"{type(err).__name__} {notes}"
result["passed"] = all(result[n] for n in NAMES)
result["notes"] = notes
print(json.dumps(result))
shutil.rmtree(top, ignore_errors=True)
