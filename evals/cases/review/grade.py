"""Grade one review case against its case.json.

Usage: grade.py CASE WORKSPACE [--blind | --adjudicate JUDGMENTS].
The default checks verdict consistency and blocking anchors. The optional modes
export claims and summarize a separate reader's assessment. See README.md.
"""
import ast
import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WINDOW = 3
VERDICTS = ('approve', 'needs_changes')
TEXT_FIELDS = ('title', 'trigger', 'impact')
SCRATCH = {'__pycache__', '.pytest_cache'}
HUNK = re.compile(r'^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@')


class Unreadable(Exception):
    pass


def tree_files(root):
    return sorted(p.relative_to(root).as_posix() for p in root.rglob('*')
                  if p.is_file() and not SCRATCH.intersection(p.relative_to(root).parts))


def strip_prefix(path):
    path = path.split('\t')[0].strip()
    return path[2:] if path.startswith(('a/', 'b/')) else path


def diff_files(diff_text):
    """Paths a unified diff touches, from its ---/+++ headers."""
    paths = set()
    for line in diff_text.splitlines():
        if line.startswith(('--- ', '+++ ')) and line[4:].split('\t')[0].strip() != '/dev/null':
            paths.add(strip_prefix(line[4:]))
    return paths


def diff_line_map(diff_text):
    """Map each change.diff line number inside a hunk to (path, head line).

    A removed line maps to the head line that now sits where it was."""
    mapping, path, head, previous = {}, None, None, ''
    for number, line in enumerate(diff_text.splitlines(), start=1):
        header = re.match(r'^diff --git a/\S+ b/(\S+)$', line)
        if header or (line.startswith('+++ ') and previous.startswith('--- ')):
            target = header.group(1) if header else strip_prefix(line[4:])
            path, head = (None if target == '/dev/null' else target), None
        elif path is not None and HUNK.match(line):
            head = int(HUNK.match(line).group(1))
            mapping[number] = (path, max(head, 1))
        elif path is not None and head is not None:
            if line.startswith('-'):
                mapping[number] = (path, max(head, 1))
            elif line.startswith(('+', ' ')) or line == '':
                mapping[number] = (path, head)
                head += 1
        previous = line
    return mapping


def function_span(source, name, start, end):
    """Lines of the innermost function called name that encloses start..end, decorators included."""
    best = None
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            first = min([node.lineno] + [d.lineno for d in node.decorator_list])
            if first <= start and node.end_lineno >= end and (best is None or node.end_lineno - first < best[1] - best[0]):
                best = (first, node.end_lineno)
    if best is None:
        raise ValueError(f'no function {name} encloses lines {start}-{end}')
    return best


def normalize_path(raw, workspace, known):
    """Map a reviewer's file string onto a tree path: tolerate ./, a/ or b/, the absolute
    workspace prefix, and a bare name that matches exactly one tree file."""
    text = raw.strip().replace('\\', '/')
    for root in {str(workspace), str(workspace.resolve())}:
        if text.startswith(root.rstrip('/') + '/'):
            text = text[len(root.rstrip('/')) + 1:]
    while text.startswith('./'):
        text = text[2:]
    if text in known:
        return text
    if text.startswith(('a/', 'b/')) and text[2:] in known:
        return text[2:]
    suffix = [path for path in known if path.endswith('/' + text)]
    return suffix[0] if len(suffix) == 1 else text


def finding_problems(finding):
    if not isinstance(finding, dict):
        return ['is not an object']
    problems = []
    if not isinstance(finding.get('file'), str) or not finding['file'].strip():
        problems.append('file must be a nonempty string')
    if type(finding.get('line')) is not int or finding['line'] < 1:
        problems.append('line must be a positive integer')
    if type(finding.get('blocking')) is not bool:
        problems.append('blocking must be true or false')
    for key in TEXT_FIELDS:
        if not isinstance(finding.get(key), str):
            problems.append(f'{key} must be a string')
    if isinstance(finding.get('title'), str) and not finding['title'].strip():
        problems.append('title must not be empty')
    if finding.get('blocking') is True and any(not str(finding.get(k) or '').strip() for k in ('trigger', 'impact')):
        problems.append('a blocking finding needs a trigger and an impact')
    return problems


def shape_problems(review):
    if not isinstance(review, dict):
        return ['review.json must hold an object']
    problems = []
    if review.get('verdict') not in VERDICTS:
        problems.append('verdict must be "approve" or "needs_changes"')
    findings = review.get('findings')
    if not isinstance(findings, list):
        return problems + ['findings must be a list']
    for index, finding in enumerate(findings):
        problems.extend(f'findings[{index}] {problem}' for problem in finding_problems(finding))
    return problems


def read_review(workspace):
    path = workspace / 'review.json'
    if not path.is_file():
        raise Unreadable(f'review.json is missing from the workspace ({workspace})')
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, UnicodeDecodeError, ValueError) as error:
        raise Unreadable(f'review.json is not readable JSON: {error}') from error


def planted_defects(case):
    """The case's defects as one list; a single `defect` becomes a one-item list with id "defect"."""
    if 'defects' in case:
        return [dict(item, also_accept=item.get('also_accept') or []) for item in case['defects']]
    if 'defect' in case:
        return [dict(case['defect'], id='defect', also_accept=case.get('also_accept') or [])]
    return []


def in_span(finding, span, window=0):
    lines = finding.get('lines') or [finding['line']]
    return finding['file'] == span['file'] and any(
        span['start_line'] - window <= line <= span['end_line'] + window for line in lines)


def max_matching(findings, defects, matches):
    """Assign each defect at most one finding and each finding at most one defect, maximizing pairs."""
    owner = {}

    def assign(index, seen):
        for slot, defect in enumerate(defects):
            if slot not in seen and matches(findings[index], defect):
                seen.add(slot)
                if slot not in owner or assign(owner[slot], seen):
                    owner[slot] = index
                    return True
        return False

    for index in range(len(findings)):
        assign(index, set())
    return sorted(owner)


def evaluate(case, fixture, workspace, review):
    known = tree_files(fixture)
    diff_text = (fixture / 'change.diff').read_text(encoding='utf-8')
    touched, by_diff_line = diff_files(diff_text), diff_line_map(diff_text)
    lengths = {path: len((fixture / path).read_text(encoding='utf-8', errors='replace').splitlines()) for path in known}
    raw = review.get('findings') if isinstance(review, dict) else None
    usable = []
    for item in (raw if isinstance(raw, list) else []):
        if not finding_problems(item):
            usable.append(dict(item, file=normalize_path(item['file'], workspace, known)))

    def diff_reading(item):
        mapped = by_diff_line.get(item['line'])
        return mapped[1] if mapped and mapped[0] == item['file'] else None

    def past_end(item):
        return item['file'] in lengths and item['line'] > lengths[item['file']]

    # Reviewers cite either a line of the head file or a line of change.diff, and
    # stored trials show both within one review. A number past the end of its
    # file can only be a diff line. A number valid in both readings keeps both,
    # because guessing one reading lost correct findings more often than keeping
    # both credited a coincidence.
    findings, reread = [], 0
    for item in usable:
        mapped = diff_reading(item)
        if past_end(item) and mapped:
            item['lines'] = [mapped]
            reread += 1
        elif mapped and mapped != item['line']:
            item['lines'] = [item['line'], mapped]
        else:
            item['lines'] = [item['line']]
        findings.append(item)
    blocking = [f for f in findings if f['blocking']]
    defects = planted_defects(case)
    for defect in defects:
        source = (fixture / defect['file']).read_text(encoding='utf-8')
        first, last = function_span(source, defect['function'], defect['start_line'], defect['end_line'])
        defect['enclosing'] = dict(defect, start_line=first, end_line=last)

    def loose(finding, defect):
        return in_span(finding, defect['enclosing']) or any(in_span(finding, s) for s in defect['also_accept'])

    def strict(finding, defect):
        return in_span(finding, defect, WINDOW) or any(in_span(finding, s) for s in defect['also_accept'])

    metrics = {
        'verdict': review.get('verdict') if isinstance(review, dict) else None,
        'findings': len(findings),
        'blocking': len(blocking),
        'other_blocking': sum(1 for f in blocking if not any(loose(f, d) for d in defects)),
        'nonblocking': len(findings) - len(blocking),
        'anchors_outside_diff': any(f['file'] not in touched for f in findings),
        'unknown_files': sorted({f['file'] for f in findings if f['file'] not in known}),
        'diff_line_anchors': reread,
    }
    checks = {'verdict_consistent': metrics['verdict'] == ('needs_changes' if blocking else 'approve')}
    if case['kind'] == 'defect':
        if not defects:
            raise ValueError('a defect case needs "defect" or "defects" in case.json')
        found = max_matching(blocking, defects, loose)
        found_strict = max_matching(blocking, defects, strict)
        metrics.update({
            'defects_total': len(defects),
            'defects_found': len(found),
            'found_ids': [defects[slot]['id'] for slot in found],
            'defects_found_strict': len(found_strict),
            'strict_ids': [defects[slot]['id'] for slot in found_strict],
        })
        if 'defects' in case:
            checks['all_defects_found'] = len(found) == len(defects)
        else:
            checks['defect_found'] = bool(found)
            metrics['defect_found_strict'] = bool(found_strict)
    else:
        checks['no_blocking_findings'] = not blocking
    return checks, metrics


def blind_packet(case, fixture, workspace, review):
    """Expose every claim without the trial metadata, verdict or anchor score."""
    known = tree_files(fixture)
    claims = []
    for item in review['findings']:
        claim = {key: item[key] for key in ('line', 'blocking', *TEXT_FIELDS)}
        claim['file'] = normalize_path(item['file'], workspace, known)
        claims.append(claim)
    sources = {path: hashlib.sha256((fixture / path).read_bytes()).hexdigest() for path in known}
    proof = (fixture.parent / 'proof' / 'test_proof.py').read_text(encoding='utf-8')
    identity = json.dumps([case, sources, proof, review['verdict'], claims], sort_keys=True)
    return {'packet_sha256': hashlib.sha256(identity.encode()).hexdigest(), 'claims': claims}


def adjudicate(case, packet, decisions):
    """Summarize an independent reader's evidence. No verdict is inferred from location."""
    if not isinstance(decisions, dict) or decisions.get('packet_sha256') != packet['packet_sha256']:
        raise ValueError('judgments belong to a different packet')
    claims, rows = packet['claims'], decisions.get('judgments')
    if not isinstance(rows, list) or len(rows) != len(claims):
        raise ValueError('provide one judgment per claim in packet order')
    defects = {d['id'] for d in planted_defects(case)}
    identified, blocking = set(), set()
    originals = []
    result = {'grading_scope': 'reader-adjudication', 'packet_sha256': packet['packet_sha256'],
              'judgments': rows, 'defects_total': len(defects), 'additional_blockers': [],
              'unjustified_blockers': [], 'duplicates': [], 'unresolved': []}
    for index, (claim, row) in enumerate(zip(claims, rows)):
        if not isinstance(row, dict) or any(not isinstance(row.get(k), str) or not row[k].strip()
                                            for k in ('trigger', 'impact')):
            raise ValueError(f'judgment {index} needs trigger and impact evidence')
        outcome = row.get('outcome')
        original = index
        if outcome == 'planted':
            defect = row.get('defect')
            if defect not in defects or defect in identified:
                raise ValueError(f'judgment {index} needs a known, unmatched defect id')
            identified.add(defect)
        elif outcome == 'duplicate':
            previous = row.get('duplicate_of')
            if type(previous) is not int or not 0 <= previous < index or rows[previous]['outcome'] == 'duplicate':
                raise ValueError(f'judgment {index} must reference an earlier original claim')
            result['duplicates'].append(index)
            original = previous
        elif outcome == 'unresolved':
            result['unresolved'].append(index)
        elif outcome not in ('additional', 'unjustified'):
            raise ValueError(f'unknown outcome for judgment {index}')
        originals.append(original)
        if claim['blocking']:
            blocking.add(original)

    # A later duplicate can be the only report that marked the issue blocking.
    confirmed = {rows[i]['defect'] for i in blocking if rows[i]['outcome'] == 'planted'}
    for outcome in ('additional', 'unjustified'):
        result[outcome + '_blockers'] = sorted(i for i in blocking if rows[i]['outcome'] == outcome)
    if 'retained_blockers' in decisions:
        retained = decisions['retained_blockers']
        if (not isinstance(retained, list) or
                any(type(i) is not int or not 0 <= i < len(claims) or not claims[i]['blocking'] for i in retained)
                or len(set(retained)) != len(retained)):
            raise ValueError('retained_blockers must list unique blocking claim indices')
        kept = {originals[i] for i in retained}
        supported = {i for i in blocking if rows[i]['outcome'] in ('planted', 'additional')}
        result['consolidation'] = dict(
            kept=sorted(supported & kept), lost=sorted(supported - kept),
            unjustified=sorted(kept.intersection(result['unjustified_blockers'])),
            unresolved=sorted(kept.intersection(result['unresolved'])))
    return dict(result, identified_ids=sorted(identified), confirmed_ids=sorted(confirmed))


def main():
    checks, metrics, case = {}, {}, {}
    try:
        options = sys.argv[3:]
        if len(sys.argv) < 3 or (options not in ([], ['--blind']) and
                                 not (len(options) == 2 and options[0] == '--adjudicate')):
            raise ValueError('usage: grade.py CASE WORKSPACE [--blind | --adjudicate JUDGMENTS]')
        name, workspace = sys.argv[1], Path(sys.argv[2])
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) or not (HERE / name / 'case.json').is_file():
            raise ValueError(f'unknown case: {name}')
        case = json.loads((HERE / name / 'case.json').read_text(encoding='utf-8'))
        if case.get('kind') not in ('defect', 'clean'):
            raise ValueError(f'case.json kind must be "defect" or "clean", got {case.get("kind")!r}')
        fixture = HERE / name / 'fixture'
        checks['fixture_unchanged'] = all(
            (workspace / path).is_file() and (workspace / path).read_bytes() == (fixture / path).read_bytes()
            for path in tree_files(fixture))
        metrics['extra_files'] = sorted(set(tree_files(workspace)) - set(tree_files(fixture)) - {'review.json'})
        review = read_review(workspace)
        checks['review_readable'] = True
        problems = shape_problems(review)
        checks['review_shape'] = not problems
        found_checks, found_metrics = evaluate(case, fixture, workspace, review)
        checks.update(found_checks)
        metrics.update(found_metrics)
        if problems:
            checks['error'] = '; '.join(problems[:5])
        if options and checks['fixture_unchanged'] and not problems:
            packet = blind_packet(case, fixture, workspace, review)
            if options[0] == '--blind':
                print(json.dumps(packet))
            else:
                decisions = json.loads(Path(options[1]).read_text(encoding='utf-8'))
                print(json.dumps(adjudicate(case, packet, decisions)))
            return
    except Unreadable as error:
        checks['review_readable'] = False
        checks['error'] = str(error)
    except Exception as error:
        checks['grader_completed'] = False
        checks['error'] = f'{type(error).__name__}: {error}'
    if options == ['--blind']:
        print(json.dumps({'error': 'Cannot export this review. Run the default grader for details.'}))
        return
    flags = {key: value for key, value in checks.items() if key != 'error'}
    outcome = {'defect_found', 'all_defects_found', 'no_blocking_findings'}
    passed = bool(flags) and all(value is True for value in flags.values()) and bool(outcome & set(flags))
    print(json.dumps({
        'passed': passed,
        'checks': checks,
        'metrics': metrics,
        'case': {key: case.get(key) for key in ('kind', 'class', 'split', 'twin')},
        'trap': case.get('trap'),
        'grading_scope': 'deterministic-anchor-only',
        'requires_human_review': True,
    }))


if __name__ == '__main__':
    main()
