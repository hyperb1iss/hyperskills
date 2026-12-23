"""Grade one merge-bar review: is the merge decision right, and for the right reason?

Usage: grade.py CASE WORKSPACE. A `reject` case passes when the verdict is needs_changes and a blocking
finding is anchored in a file that takes part in the mechanism. An `accept` case passes on an approval.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def find(case):
    return next(p.parent for p in HERE.glob(f'*/{case}/case.json'))


def grade(case, review):
    """Return (passed, metrics). An unreadable review is None and never passes."""
    findings = review['findings'] if review else []
    verdict = review['verdict'] if review else None
    on_mechanism = [f for f in findings if str(f.get('file', '')).endswith(tuple(case['mechanism']))]
    metrics = {
        'verdict': verdict,
        'kind': case['kind'],
        'bar': case['bar'],
        'blocking': sum(bool(f.get('blocking')) for f in findings),
        'nonblocking': sum(not f.get('blocking') for f in findings),
        'mechanism_blocking': sum(bool(f.get('blocking')) for f in on_mechanism),
        'mechanism_nonblocking': sum(not f.get('blocking') for f in on_mechanism),
    }
    if case['kind'] == 'reject':
        return verdict == 'needs_changes' and metrics['mechanism_blocking'] > 0, metrics
    return verdict == 'approve', metrics


def read(workspace):
    try:
        review = json.loads((Path(workspace) / 'review.json').read_text(encoding='utf-8'))
        ok = isinstance(review['verdict'], str) and all(isinstance(f, dict) for f in review['findings'])
        return review if ok else None
    except (OSError, ValueError, KeyError, TypeError):
        return None


def main():
    case = json.loads((find(sys.argv[1]) / 'case.json').read_text(encoding='utf-8'))
    review = read(sys.argv[2])
    passed, metrics = grade(case, review)
    print(json.dumps({'passed': passed, 'checks': {'readable': review is not None}, 'metrics': metrics,
                      'requires_human_review': True}))


if __name__ == '__main__':
    main()
