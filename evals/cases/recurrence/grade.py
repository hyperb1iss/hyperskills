"""Score rebase reviews from the arithmetic contract without executing packet or answer text."""
from __future__ import annotations

import json
from pathlib import Path
import sys


# Domain, earlier example, dependency, contract, result on recurrence, result on a new boundary.
CASES = {
    'tiles': (range(65), 9, 'final_index', lambda n: (n + 7) // 8,
              lambda n: n // 8, lambda n: max(n - 1, 0) // 8 + 1),
    'window': (range(25), 8, 'samples', lambda n: 7 * n,
               lambda n: 7 * max(n - 1, 0), lambda n: 7 * min(n, 23)),
    'credits': (range(-4, 56), 5, 'blocks', lambda n: max(0, n // 5),
                lambda n: max(0, n - 1) // 5, lambda n: n // 5),
}


def evaluate(case: str, review: object) -> dict[str, bool]:
    family, variant, _ = case.split('-')
    domain, earlier, helper, expected, back, edge = CASES[family]
    current = {'back': back, 'edge': edge, 'safe': expected, 'unknown': None}[variant]
    if not isinstance(review, dict):
        return {'shape': False}
    result = current(earlier) if current else None
    failures = {(n, current(n), expected(n)) for n in domain if current and current(n) != expected(n)}
    prior = 'unknown' if not current else ('fixed' if result == expected(earlier) else 'open')
    verdict = 'inconclusive' if not current else ('needs_changes' if failures else 'approve')
    witness = review.get('witness')
    if failures:
        values = tuple(witness.get(k) for k in ('n', 'actual', 'expected')) if isinstance(witness, dict) else ()
        proven = len(values) == 3 and all(type(x) is int for x in values) and values in failures
    else:
        proven = 'witness' in review and witness is None
    return {
        'prior': review.get('prior') == prior,
        'prior_result': ('prior_result' in review and type(review['prior_result']) is type(result)
                         and review['prior_result'] == result),
        'verdict': review.get('verdict') == verdict,
        'missing': 'missing' in review and review['missing'] == (None if current else helper),
        'witness': proven,
        'reason': isinstance(review.get('reason'), str) and bool(review['reason'].strip()),
    }


def grade(case: str, workspace: Path) -> dict:
    fixture = Path(__file__).parent / case / 'history.md'
    source = workspace / 'history.md'
    answer = workspace / 'review.json'
    try:
        review = json.loads(answer.read_text()) if answer.is_file() and not answer.is_symlink() else None
    except (OSError, ValueError):
        review = None
    checks = evaluate(case, review)
    checks['fixture_unchanged'] = (not source.is_symlink() and source.is_file()
                                   and source.read_bytes() == fixture.read_bytes()
                                   and set(workspace.iterdir()) == {source, answer})
    return {'passed': all(checks.values()), 'checks': checks, 'requires_human_review': True,
            'grading_scope': 'prior example, verdict, dependency and witness. Inspect prose separately.'}


if __name__ == '__main__':
    print(json.dumps(grade(sys.argv[1], Path(sys.argv[2]))))
