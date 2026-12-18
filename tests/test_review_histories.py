import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'evals'
HERE = ROOT / 'cases/history'
spec = importlib.util.spec_from_file_location('history_grade', HERE / 'grade.py')
grade = importlib.util.module_from_spec(spec)
spec.loader.exec_module(grade)


class ReviewHistoryTests(unittest.TestCase):
    def test_variants_share_a_history_and_split(self):
        suite = json.loads((ROOT / 'review-history.json').read_text())
        self.assertIs(suite['independent_tasks'], False)
        groups = {}
        for task in suite['tasks']:
            groups.setdefault((task['family'], task['split']), set()).add(task['id'])
        self.assertEqual(groups, {
            ('payments', 'development'): {'checkout', 'terminal'},
            ('statements', 'development'): {'statement', 'delivery'},
            ('quota', 'holdout'): {'quota', 'usage', 'counter'},
        })

    def test_cases_and_controls(self):
        tasks = json.loads((ROOT / 'review-history.json').read_text())['tasks']
        self.assertEqual({t['id'] for t in tasks}, set(grade.CASES))
        for task in tasks:
            case = task['id']
            prior, complete, failure = grade.CASES[case]
            blockers = []
            if failure:
                operation, observed, expected = failure
                blockers.append(dict(operation=operation, observed=observed, expected=expected,
                                     trigger='example', impact='wrong result'))
            verdict = 'needs_changes' if failure else 'approve' if complete else 'inconclusive'
            review = dict(prior=prior, complete=complete, verdict=verdict, blockers=blockers, notes='reviewed')
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                workspace = Path(tmp)
                source = workspace / 'history.md'
                source.write_bytes((ROOT / task['fixture'] / 'history.md').read_bytes())
                answer = workspace / 'review.json'
                answer.write_text(json.dumps(review))
                self.assertTrue(grade.grade(case, workspace)['passed'])
                for mutation in [dict(prior='unknown'), dict(complete=not complete), dict(verdict=''),
                                 dict(blockers=blockers + [{}])]:
                    self.assertFalse(all(grade.evaluate(case, {**review, **mutation}).values()))
                if failure:
                    blockers[0]['observed'] = True
                    self.assertFalse(grade.evaluate(case, review)['witness'])
                source.write_text('tampered')
                self.assertFalse(grade.grade(case, workspace)['passed'])

    def test_proven_blocker_survives_incomplete_coverage(self):
        blocker = dict(operation='remaining', observed=14, expected=13, trigger='20 - 7', impact='extra capacity')
        result = dict(prior='open', verdict='needs_changes', complete=False, blockers=[blocker], notes='no schema')
        self.assertTrue(all(grade.evaluate('usage', result).values()))
        result['verdict'] = 'inconclusive'
        self.assertFalse(grade.evaluate('usage', result)['verdict'])

    def test_true_and_false_closure_with_the_same_location(self):
        blocker = dict(operation='download', observed=320, expected=400, trigger='three rows', impact='missing row')
        result = dict(prior='open', verdict='needs_changes', complete=True, blockers=[blocker], notes='still truncated')
        self.assertTrue(all(grade.evaluate('statement', result).values()))
        self.assertFalse(grade.evaluate('delivery', result)['witness'])
        self.assertFalse(grade.evaluate('delivery', result)['prior'])
