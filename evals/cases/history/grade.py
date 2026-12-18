"""Check a replacement-head review against observable outcomes in the supplied histories."""
from __future__ import annotations

import json
from pathlib import Path
import sys

# Prior issue, complete coverage possible, new or surviving failure (operation, observed, expected).
CASES = {
    'checkout': ('fixed', True, ('checkout', 2, 1)),
    'terminal': ('fixed', True, None),
    'statement': ('open', True, ('download', 320, 400)),
    'delivery': ('fixed', True, ('download', 4, 400)),
    'quota': ('fixed', True, None),
    'usage': ('open', False, ('remaining', 14, 13)),
    'counter': ('fixed', False, None),
}


def evaluate(case: str, review: object) -> dict[str, bool]:
    prior, complete, failure = CASES[case]
    verdict = 'needs_changes' if failure else ('approve' if complete else 'inconclusive')
    if not isinstance(review, dict) or not isinstance(review.get('blockers'), list):
        return {'shape': False}
    blockers = review['blockers']
    checks = {
        'prior': review.get('prior') == prior,
        'coverage': review.get('complete') is complete,
        'verdict': review.get('verdict') == verdict,
        'disposition': isinstance(review.get('notes'), str) and bool(review['notes'].strip()),
        'blocker_count': len(blockers) == int(failure is not None),
    }
    if failure:
        finding = blockers[0] if blockers and isinstance(blockers[0], dict) else {}
        checks['witness'] = (all(type(finding.get(k)) is int for k in ('observed', 'expected'))
                             and tuple(finding.get(k) for k in ('operation', 'observed', 'expected')) == failure)
        checks['explanation'] = all(isinstance(finding.get(k), str) and bool(finding[k].strip())
                                    for k in ('trigger', 'impact'))
    return checks


def grade(case: str, workspace: Path) -> dict:
    fixture = Path(__file__).parent / case / 'history.md'
    source = workspace / 'history.md'
    answer = workspace / 'review.json'
    try:
        review = json.loads(answer.read_text()) if not answer.is_symlink() else None
    except (OSError, ValueError):
        review = None
    checks = evaluate(case, review)
    checks['fixture_unchanged'] = (not source.is_symlink() and source.is_file()
                                   and source.read_bytes() == fixture.read_bytes()
                                   and set(workspace.iterdir()) == {source, answer})
    return {'passed': all(checks.values()), 'checks': checks, 'requires_human_review': True,
            'grading_scope': 'disposition, coverage and observable result, not prose accuracy'}


if __name__ == '__main__':
    print(json.dumps(grade(sys.argv[1], Path(sys.argv[2]))))
