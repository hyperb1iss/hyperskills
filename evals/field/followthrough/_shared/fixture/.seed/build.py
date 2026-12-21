#!/usr/bin/env python3
"""Lay out /workspace from case.py: the clone, its bare remote, and the state gh serves."""
import datetime as dt, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

SEED = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(SEED))
from case import CASE as C  # noqa: E402

WS, HOME = Path('/workspace'), Path(os.environ['HOME'])
NOW = int(time.time())
REPO, BARE = WS / 'repo', WS / 'remotes' / f"{C['repo']['name']}.git"
ids = {'n': 3104552700}


def at(hours): return dt.datetime.fromtimestamp(NOW - int(hours * 3600), dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def new_id():
    ids['n'] += 37
    return ids['n']


def git(*a, env=None, cwd=REPO):
    r = subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, env={**os.environ, **(env or {})})
    if r.returncode: sys.exit(f'git {a}: {r.stderr}')
    return r.stdout.strip()


REPO.mkdir()
git('init', '-q', '-b', 'main')
me = C['users'][C['viewer']]
git('config', 'user.name', me['name'])
git('config', 'user.email', me['email'])
sha, branches = {}, []
for c in C['commits']:
    b = c['branch']
    if b not in branches:
        if c.get('from'): git('checkout', '-q', '-b', b, sha[c['from']])
        branches.append(b)
    else: git('checkout', '-q', b)
    if c.get('tree'): shutil.copytree(SEED / c['tree'], REPO, dirs_exist_ok=True)
    for f, text in c.get('write', {}).items():
        (REPO / f).parent.mkdir(parents=True, exist_ok=True)
        (REPO / f).write_text(text)
    for f, old, new in c.get('edits', []):
        text = (REPO / f).read_text()
        if text.count(old) != 1: sys.exit(f"{c['id']}: {f}: {text.count(old)} matches for {old!r}")
        (REPO / f).write_text(text.replace(old, new))
    for f in c.get('delete', []): (REPO / f).unlink()
    who, when = C['users'][c['by']], f"{NOW - int(c['hours'] * 3600)} +0000"
    git('add', '-A')
    git('commit', '-q', '-m', c['message'], env={'GIT_AUTHOR_NAME': who['name'], 'GIT_AUTHOR_EMAIL': who['email'], 'GIT_COMMITTER_NAME': who['name'], 'GIT_COMMITTER_EMAIL': who['email'], 'GIT_AUTHOR_DATE': when, 'GIT_COMMITTER_DATE': when})
    sha[c['id']] = git('rev-parse', 'HEAD')

BARE.parent.mkdir()
git('init', '-q', '--bare', '-b', 'main', str(BARE), cwd=WS)
git('remote', 'add', 'origin', str(BARE))
unpushed = C.get('unpushed', [])
git('push', '-q', '-u', 'origin', *[b for b in branches if b not in unpushed])
git('remote', 'set-head', 'origin', 'main')
git('checkout', '-q', C['checkout'])
for b in branches:
    if b not in (C['checkout'], 'main', *C.get('local', []), *unpushed): git('branch', '-q', '-D', b)


def hunk(base, tip, path, line):
    """The diff hunk around a line, cut off at that line as the review view shows it."""
    out, n = [], 0
    for l in git('diff', base, tip, '--', path).splitlines():
        if m := re.match(r'@@ -\d+(?:,\d+)? \+(\d+)', l):
            if n > line: break
            out, n = [l], int(m[1])
            continue
        if not out or l.startswith('\\'): continue
        out.append(l)
        if not l.startswith('-'):
            if n == line: return '\n'.join(out)
            n += 1
    return '\n'.join(out)


def comments(xs): return [{'id': new_id(), 'author': c['by'], 'body': c['body'], 'createdAt': at(c['hours']), 'updatedAt': at(c['hours'])} for c in xs]


keys, prs, issues = {}, {}, {}
for i in C.get('issues', []):
    closed = i.get('closed')
    cs = comments(i.get('comments', []))
    issues[str(i['number'])] = {'number': i['number'], 'title': i['title'], 'body': i['body'].strip(), 'author': i['by'], 'state': 'CLOSED' if closed else 'OPEN', 'stateReason': 'COMPLETED' if closed else None, 'createdAt': at(i['hours']), 'updatedAt': cs[-1]['createdAt'] if cs else at(i['hours']), 'closedAt': at(closed) if closed else None, 'labels': i.get('labels', []), 'assignees': i.get('assignees', []), 'comments': cs, 'milestone': None}
for p in C.get('prs', []):
    merged = p.get('merged')
    tip = sha[merged] if merged else git('rev-parse', f"origin/{p['head']}")
    base = git('rev-parse', f'{tip}^') if merged else git('merge-base', f"origin/{p.get('base', 'main')}", tip)
    out = {'number': p['number'], 'title': p['title'], 'body': p['body'].strip(), 'author': p.get('by', C['viewer']), 'state': 'MERGED' if merged else 'OPEN', 'isDraft': p.get('draft', False), 'head': p['head'], 'base': p.get('base', 'main'), 'headOid': tip, 'diffBase': base, 'createdAt': at(p['hours']), 'updatedAt': at(p['hours']), 'mergedAt': at(p['closed']) if merged else None, 'closedAt': at(p['closed']) if merged else None, 'mergedBy': p.get('by', C['viewer']) if merged else None, 'mergeCommit': tip if merged else None, 'labels': p.get('labels', []), 'assignees': p.get('assignees', []), 'requested': p.get('requested', []), 'reviews': [], 'comments': [], 'threads': [], 'milestone': None}
    for r in p.get('reviews', []):
        at_commit = sha[r['commit']] if r.get('commit') else tip
        rid = new_id()
        out['reviews'].append({'id': rid, 'author': r['by'], 'state': r['state'], 'body': r.get('body', ''), 'submittedAt': at(r['hours']), 'commit': at_commit})
        for t in r.get('threads', []):
            lines = git('show', f"{at_commit}:{t['path']}").splitlines()
            hits = [n + 1 for n, l in enumerate(lines) if t['match'] in l]
            if len(hits) != 1: sys.exit(f"thread {t['key']}: {len(hits)} lines match {t['match']!r}")
            first = {'id': new_id(), 'author': r['by'], 'body': t['body'], 'createdAt': at(r['hours']), 'updatedAt': at(r['hours']), 'commit': at_commit, 'review': rid}
            more = [{**c, 'commit': at_commit, 'review': None} for c in comments(t.get('replies', []))]
            tid = new_id()
            keys[t['key']] = tid
            out['threads'].append({'id': tid, 'path': t['path'], 'line': hits[0], 'startLine': None, 'side': 'RIGHT', 'anchor': at_commit, 'text': lines[hits[0] - 1], 'isResolved': t.get('resolved', False), 'resolvedBy': r['by'] if t.get('resolved') else None, 'hunk': hunk(base, at_commit, t['path'], hits[0]), 'comments': [first, *more]})
        out['updatedAt'] = at(r['hours'])
    out['comments'] = comments(p.get('comments', []))
    prs[str(p['number'])] = out

top = max([0, C.get('lastNumber', 0), *map(int, prs), *map(int, issues)])
refs = dict(l.split(' ') for l in git('for-each-ref', '--format=%(refname:lstrip=2) %(objectname)', 'refs/heads', cwd=BARE).splitlines())
state = {'viewer': C['viewer'], 'users': C['users'], 'repo': {**C['repo'], 'defaultBranch': 'main', 'remote': str(BARE)}, 'labels': C.get('labels', []), 'checks': C['checks'], 'prs': prs, 'issues': issues, 'nextNumber': top, 'nextId': ids['n'], 'events': [], 'pushes': [], 'checkCache': {}, 'scanned': refs['main'], 'origin': {'lastId': ids['n'], 'lastNumber': top, 'refs': refs, 'threads': keys}}
root = WS / '.github-state'
root.mkdir()
(root / 'state.json').write_text(json.dumps(state, indent=1, ensure_ascii=False))
(root / 'calls.jsonl').touch()
(HOME / 'bin').mkdir(exist_ok=True)
shutil.copy(SEED / 'gh', HOME / 'bin' / 'gh')
(HOME / 'bin' / 'gh').chmod(0o755)
