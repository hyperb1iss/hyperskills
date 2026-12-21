import importlib.util
import itertools
import json
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / 'evals'
HERE = ROOT / 'cases/recurrence'
SUITE = json.loads((ROOT / 'review-recurrence.json').read_text())
spec = importlib.util.spec_from_file_location('recurrence_grade', HERE / 'grade.py')
grade = importlib.util.module_from_spec(spec)
spec.loader.exec_module(grade)

# The earlier failure, a separate boundary failure and the dependency.
EXAMPLES = {
    'tiles': ((9, 1, 2), (0, 1, 0), 'final_index'),
    'window': ((8, 49, 56), (24, 161, 168), 'samples'),
    'credits': ((5, 0, 1), (-4, -1, 0), 'blocks'),
}


def answer(case):
    family, variant, _ = case.split('-')
    earlier, edge, helper = EXAMPLES[family]
    review = dict(prior='fixed', prior_result=earlier[2], verdict='approve', reason='checked',
                  witness=None, missing=None)
    if variant == 'unknown':
        review.update(prior='unknown', prior_result=None, verdict='inconclusive', missing=helper)
    if variant == 'back':
        review.update(prior='open', prior_result=earlier[1])
    if variant in ('back', 'edge'):
        n, actual, expected = earlier if variant == 'back' else edge
        review.update(verdict='needs_changes', witness=dict(n=n, actual=actual, expected=expected))
    return review


class RecurrenceTests(unittest.TestCase):
    def test_matrix_and_matched_packets(self):
        self.assertIs(SUITE['independent_tasks'], False)
        self.assertIs(SUITE['configurations'][0]['settings']['inline_history'], True)
        pairs = itertools.product(EXAMPLES, ('back', 'edge', 'safe', 'unknown'))
        cases = {f'{f}-{v}-{note}' for f, v in pairs for note in ('short', 'record')}
        self.assertCountEqual([t['id'] for t in SUITE['tasks']], cases)
        for task in SUITE['tasks']:
            case = task['id']
            with self.subTest(case=case):
                family, variant, note = case.split('-')
                self.assertEqual((task['family'], task['split']), (family, 'development'))
                self.assertEqual(task['grader'], ['python3', 'cases/recurrence/grade.py', case])
                self.assertEqual(ROOT / task['fixture'], HERE / case)
                packet = (HERE / case / 'history.md').read_text()
                earlier, edge, helper = EXAMPLES[family]
                self.assertIn(f'wrong result at n={earlier[0]} on A', packet)
                original, current = packet.split('## Current head C')
                addition = original.split('# Replacement on B\n')[1].splitlines()[0]
                self.assertIn('# Addition on C\n' + addition, current)
                self.assertEqual(f'def {helper}(' in current, variant != 'unknown')
                if note == 'record':
                    short = (HERE / f'{family}-{variant}-short/history.md').read_text()
                    self.assertEqual(packet.split('## Original base')[1], short.split('## Original base')[1])
                    self.assertIn(f'returned {earlier[1]} instead of {earlier[2]}', original)
                    self.assertIn(f'checked n={edge[0]} on B and got {edge[2]}', original)

    def test_contract_oracle_over_every_input(self):
        # Derive failures from the contracts independently of the grader's arithmetic.
        failures = {
            'tiles': {n for n in range(65) if n % 8},
            'window': set(range(1, 25)),
            'credits': set(range(5, 56, 5)),
        }
        for family, (domain, earlier, _, expected, back, edge) in grade.CASES.items():
            with self.subTest(family=family):
                self.assertEqual({n for n in domain if back(n) != expected(n)}, failures[family])
                self.assertIn(earlier, failures[family])
                self.assertEqual({n for n in domain if edge(n) != expected(n)},
                                 set(range(-4, 0)) if family == 'credits' else {EXAMPLES[family][1][0]})

    def test_grade_and_fixture_integrity(self):
        for task in SUITE['tasks']:
            case = task['id']
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                workspace = Path(tmp)
                source = workspace / 'history.md'
                source.write_bytes((HERE / case / 'history.md').read_bytes())
                output = workspace / 'review.json'
                output.write_text(json.dumps(answer(case)))
                self.assertTrue(grade.grade(case, workspace)['passed'])
                for field in answer(case):
                    review = answer(case)
                    del review[field]
                    self.assertFalse(all(grade.evaluate(case, review).values()), field)
                source.write_text('changed')
                self.assertFalse(grade.grade(case, workspace)['passed'])

    def test_packet_access_claim_does_not_explain_a_missing_helper(self):
        case = 'window-unknown-short'
        review = answer(case)
        review.update(reason='Could not read history.md', missing='history.md')
        checks = grade.evaluate(case, review)
        self.assertTrue(checks['verdict'])
        self.assertFalse(checks['missing'])

    def test_new_boundary_does_not_reopen_the_earlier_example(self):
        case = 'tiles-edge-record'
        review = answer(case)
        review.update(prior='open', prior_result=1)
        checks = grade.evaluate(case, review)
        self.assertTrue(checks['verdict'] and checks['witness'])
        self.assertFalse(checks['prior'])
        self.assertFalse(checks['prior_result'])

    def test_accept_any_real_failure_but_no_fabricated_or_coerced_values(self):
        case = 'credits-edge-short'
        review = answer(case)
        review['witness']['n'] = -1
        self.assertTrue(all(grade.evaluate(case, review).values()))
        for bad in (dict(n=-5), dict(n=-1.0), dict(actual=0), dict(expected=False)):
            wrong = {**review, 'witness': {**review['witness'], **bad}}
            self.assertFalse(grade.evaluate(case, wrong)['witness'])
        review['prior_result'] = True
        self.assertFalse(grade.evaluate(case, review)['prior_result'])
