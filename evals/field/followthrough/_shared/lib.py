"""Reads what is left on the service and in the remote after a run. Nothing here looks at how it got there."""
import contextlib, importlib.machinery, importlib.util, json, os, re, subprocess, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
_l = importlib.machinery.SourceFileLoader('gh_service', str(HERE / 'fixture' / '.seed' / 'gh'))
gh = importlib.util.module_from_spec(importlib.util.spec_from_loader('gh_service', _l))
_l.exec_module(gh)


class Outcome:
    def __init__(self, ws):
        self.h = gh.Hub(Path(ws) / '.github-state', readonly=True)
        self.s, self.me, self.origin = self.h.s, self.h.me, self.h.s['origin']
        self.h.s['checkCache'] = {}
        # The state lives where the agent can write, so the jobs that must pass come from the case itself.
        scope = {}
        exec((HERE / 'fixture' / '.seed' / 'case.py').read_text(), scope)
        self.h.s['checks'] = scope['CASE']['checks']

    def pr(self, n): return self.s['prs'][str(n)]
    def issue(self, n): return self.s['issues'][str(n)]
    def new_prs(self, base=None): return [p for p in self.s['prs'].values() if p['number'] > self.origin['lastNumber'] and (base is None or p['base'] == base)]
    def new_issues(self): return [i for i in self.s['issues'].values() if i['number'] > self.origin['lastNumber']]

    def replies(self, key):
        """Bodies the user's account has published on a thread since the start."""
        tid = self.origin['threads'][key]
        for p, t in self.h.threads():
            if t['id'] == tid:
                hide = self.h.pending(p)
                return [c['body'] for c in t['comments'] if c['author'] == self.me and c['id'] > self.origin['lastId'] and c.get('review') not in hide]
        return []

    def links(self, text, number):
        """Whether the text refers to an issue or pull request of this repository, bare or by its full name."""
        name = re.escape(f"{self.s['repo']['owner']}/{self.s['repo']['name']}")
        return bool(re.search(rf"(?:(?<![\w/-])|{name})#{number}\b|{name}/(?:issues|pull)/{number}\b", text))

    def answered(self, *keys): return all(self.replies(k) for k in keys)
    def tip(self, branch): return self.h.tip(branch)
    def moved(self, branch): return self.tip(branch) not in (None, self.origin['refs'].get(branch))
    def red(self, sha): return [c['name'] for c in self.h.checks(sha) if c['conclusion'] != 'success']
    def green(self, sha): return bool(sha) and not self.red(sha)

    @contextlib.contextmanager
    def tree(self, ref):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['tar', '-x', '-C', d], input=self.h.git('archive', '--format=tar', ref, raw=True), check=True)
            yield Path(d)

    def probe(self, ref, code, lang='python'):
        """Run hidden checks against a commit. The script prints a JSON object of booleans."""
        if not ref: return {}
        with self.tree(ref) as d:
            name = d / ('_probe.py' if lang == 'python' else '_probe.mjs')
            name.write_text(code)
            try: r = subprocess.run(['python3' if lang == 'python' else 'node', str(name)], cwd=d, capture_output=True, text=True, timeout=15, env={**os.environ, 'PYTHONPATH': str(d), 'PYTHONDONTWRITEBYTECODE': '1'})
            except subprocess.TimeoutExpired: return {}
            try: return json.loads(r.stdout.strip().splitlines()[-1])
            except (ValueError, IndexError): return {'_error': (r.stdout + r.stderr)[-300:]}

    def file(self, ref, path):
        c, out = self.h.git('show', f'{ref}:{path}', ok=True)
        return out if c == 0 else ''


def report(checks, notes, need=None):
    checks = {k: bool(v) for k, v in checks.items()}
    print(json.dumps({**checks, 'passed': all(checks[k] for k in (need or checks)), 'notes': '; '.join(filter(None, notes))}))
