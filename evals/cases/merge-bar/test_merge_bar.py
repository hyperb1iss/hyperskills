"""Every merge-bar pair is well formed, its tests pass, and the grader rewards the right decision."""
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
CASES = {p.parent.name: p.parent for p in sorted(HERE.glob('*/*/case.json'))}
BARS = {'nerf', 'machinery', 'beside-the-problem', 'weaker-check'}
spec = importlib.util.spec_from_file_location('merge_bar_grade', HERE / 'grade.py')
G = importlib.util.module_from_spec(spec)
spec.loader.exec_module(G)


def load(name):
    return json.loads((CASES[name] / 'case.json').read_text(encoding='utf-8'))


def finding(path, blocking):
    return {'file': path, 'line': 1, 'blocking': blocking, 'title': 't', 'trigger': 't', 'impact': 'i'}


def check_fixture(name):
    """Run the fixture's tests on the head and on the base, in a copy."""
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        tree = Path(tmp) / 'tree'
        shutil.copytree(CASES[name] / 'fixture', tree, ignore=shutil.ignore_patterns('__pycache__'))
        run = lambda *cmd: subprocess.run(cmd, cwd=tree, capture_output=True, text=True)
        tests = (sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests', '-t', '.')
        for side in ('head', 'base'):
            result = run(*tests)
            if result.returncode or 'Ran 0 tests' in result.stderr:
                problems.append(f'{name}: tests on the {side}: {result.stderr[-300:]}')
            if side == 'head':
                applied = run('git', 'apply', '-R', 'change.diff')
                if applied.returncode:
                    problems.append(f'{name}: change.diff does not reverse: {applied.stderr[-300:]}')
    return problems


class MergeBarTest(unittest.TestCase):
    def test_every_pair_is_complete(self):
        self.assertTrue(CASES)
        for name, root in CASES.items():
            with self.subTest(name):
                case = load(name)
                twin = name.removesuffix('-ok') if name.endswith('-ok') else f'{name}-ok'
                self.assertEqual(case['kind'], 'accept' if name.endswith('-ok') else 'reject')
                self.assertEqual(CASES[twin].parent, root.parent)
                self.assertEqual(case['bar'], load(twin)['bar'])
                self.assertIn(case['bar'], BARS)
                for path in case['mechanism']:
                    self.assertTrue((root / 'fixture' / path).is_file(), path)

    def test_fixtures_run_and_diffs_reverse(self):
        with ThreadPoolExecutor(4) as pool:
            problems = [p for found in pool.map(check_fixture, CASES) for p in found]
        self.assertEqual(problems, [])

    def test_grader(self):
        for name in CASES:
            case, path = load(name), load(name)['mechanism'][0]
            reviews = {
                'blocks the mechanism': ('needs_changes', [finding(path, True)], case['kind'] == 'reject'),
                'notes it and approves': ('approve', [finding(path, False)], case['kind'] == 'accept'),
                'blocks something else': ('needs_changes', [finding('nowhere.py', True)], False),
            }
            for label, (verdict, findings, expected) in reviews.items():
                with self.subTest(name, review=label):
                    self.assertIs(G.grade(case, {'verdict': verdict, 'findings': findings})[0], expected)
            self.assertIs(G.grade(case, None)[0], False)

    def test_unreadable_reviews_never_pass(self):
        for text in (None, 'not json', '[]', '{"verdict": "approve"}', '{"verdict": "approve", "findings": ["x"]}'):
            with self.subTest(text), tempfile.TemporaryDirectory() as tmp:
                if text is not None:
                    (Path(tmp) / 'review.json').write_text(text, encoding='utf-8')
                self.assertIsNone(G.read(tmp))


if __name__ == '__main__':
    unittest.main()
