"""Check the field runner's planning, event parsing and arithmetic without Docker or a model."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as runner  # noqa: E402


def lines(*events):
    return '\n'.join(['not json', *map(json.dumps, events)])


GIT = '\n'.join(f'A long sentence that only the git skill has in it, and it is number {n} of them.' for n in range(4))
SKILLS = {'git': {runner.squeeze(line)[:70] for line in GIT.splitlines()}, 'plan': {'nothing like this comes back'}}


def result(call, content, **extra):
    return {'type': 'user', 'message': {'content': [{'type': 'tool_result', 'tool_use_id': call, 'content': content, **extra}]}}


def use(call, name, **given):
    return {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'id': call, 'name': name, 'input': given}]}}


class Parsing(unittest.TestCase):
    def test_claude_events(self):
        seen = runner.parse('claude', lines(
            {'type': 'user', 'message': {'content': 'a plain prompt'}},
            use('1', 'Skill', skill='plugin:dream'), result('1', 'Launching skill: dream'),
            use('2', 'Read', file_path='/s/git/SKILL.md'), result('2', [{'type': 'text', 'text': GIT}]),
            use('3', 'Skill', skill='deslop'), result('3', 'no such skill', is_error=True),
            {'type': 'result', 'is_error': False, 'result': 'done', 'total_cost_usd': 0.5,
             'usage': {'input_tokens': 1, 'output_tokens': 2, 'cache_read_input_tokens': 3, 'cache_creation_input_tokens': None}}), SKILLS)
        self.assertEqual((seen['finished'], seen['final'], seen['tokens'], seen['cost_usd']), (True, 'done', 6, 0.5))
        self.assertEqual(seen['skills'], ['dream', 'git'])

    def test_a_subagent_does_not_open_a_skill_for_its_parent(self):
        events = [{**event, 'parent_tool_use_id': 'x'} for event in (use('1', 'Read', file_path='x'), result('1', GIT))]
        self.assertEqual(runner.parse('claude', lines(*events), SKILLS)['skills'], [])

    def test_codex_events(self):
        def command(text, output, code=0):
            return {'type': 'item.completed', 'item': {'type': 'command_execution', 'command': text, 'aggregated_output': output, 'exit_code': code}}
        ending = [{'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'done'}},
                  {'type': 'turn.completed', 'usage': {'input_tokens': 5, 'output_tokens': 2}}]
        seen = runner.parse('codex', lines(command('cat git/SKILL.md; git status', GIT, 128), *ending), SKILLS)
        self.assertEqual((seen['finished'], seen['final'], seen['tokens'], seen['skills']), (True, 'done', 7, ['git']))
        for named in (command('ls git/SKILL.md', 'git/SKILL.md'), command('cat git/SKILL.md', 'No such file', 1)):
            self.assertEqual(runner.parse('codex', lines(named, *ending), SKILLS)['skills'], [])
        self.assertFalse(runner.parse('codex', lines(*ending, {'type': 'turn.failed', 'error': 'x'}))['finished'])

    def test_every_skill_has_lines_of_its_own(self):
        for name, own in runner.skill_lines(HERE.parents[1] / 'skills').items():
            self.assertGreaterEqual(len(own), 3, name)

    def test_an_interrupted_stream_is_not_finished(self):
        for host in ('claude', 'codex'):
            self.assertFalse(runner.parse(host, '{"type": "assist')['finished'])


class Planning(unittest.TestCase):
    spec = {'repeats': 2, 'models': [{'id': 'a'}, {'id': 'b', 'arms': ['none']}], 'arms': {'none': {}, 'skill': {}}}

    def test_arms_of_a_pair_run_together(self):
        selected = runner.cases(['sibling'], 'development')
        planned = runner.plan(self.spec, selected)
        self.assertEqual(planned, runner.plan(self.spec, selected))
        self.assertEqual(len(planned), len(selected) * 2 * 3)
        pairs = [trial for trial in planned if trial['model'] == 'a']
        for case in {trial['case'] for trial in pairs}:
            places = [index for index, trial in enumerate(planned) if (trial['case'], trial['model'], trial['repeat']) == (case, 'a', 0)]
            self.assertEqual(places[1] - places[0], 1)

    def test_home_carries_only_what_the_arm_declares(self):
        with tempfile.TemporaryDirectory() as root:
            skill = Path(root) / 'SKILL.md'
            skill.write_text('---\nname: x\n---\nBody.\n')
            for host, directory, name in (('claude', '.claude', 'CLAUDE.md'), ('codex', '.codex', 'AGENTS.md')):
                bare, loaded = Path(root) / f'{host}-bare', Path(root) / f'{host}-loaded'
                for home, arm in ((bare, {}), (loaded, {'preload': [str(skill)]})):
                    home.mkdir()
                    runner.home_builder(host, arm, 'model_provider = "x"')(home)
                self.assertFalse((bare / directory / name).exists())
                self.assertEqual((loaded / directory / name).read_text(), 'Body.\n')

    def test_every_case_is_complete(self):
        every = runner.cases()
        self.assertEqual(len({case.id for case in every}), len(every))
        for case in every:
            self.assertIn(case.split, ('development', 'holdout'))
            if case.skill:
                self.assertTrue(case.skill == 'none' or (HERE.parents[1] / 'skills' / case.skill / 'SKILL.md').is_file(), case.skill)
                continue
            for name in ('grade.py', 'good.sh', 'alt.sh', 'bad.sh'):
                self.assertTrue((case.directory / name).is_file(), case.id)


    def test_a_spec_that_would_waste_trials_is_refused(self):
        base = {**self.spec, 'env': {}}
        for change in ({'models': [{'id': 'a'}, {'id': 'a'}]}, {'models': [{'id': 'a/b'}]}, {'arms': {'a--b': {}}}, {'env': {'claude': ['FIELD_UNSET']}}):
            with self.assertRaises(SystemExit):
                runner.check_spec({**base, **change}, [])
        with self.assertRaises(SystemExit):
            runner.check_spec(base, runner.cases(['routing']))
        runner.check_spec(base, runner.cases(['sibling']))


class Trials(unittest.TestCase):
    """The parts of a trial that decide a score, with the container replaced."""

    def run_trial(self, out, stream, code=0, case=None, grade=None):
        class Fake:
            def __init__(self, *_): pass
            def __enter__(self): return self
            def __exit__(self, *_): return None
            def run(self, *_, **__): return subprocess.CompletedProcess([], code, stream, 'key is hunter2-hunter2')
            def diff(self): return ''
            def grade(self, _):
                if isinstance(grade, Exception):
                    raise grade
                return grade
        spec = {'image': 'x', 'models': [{'id': 'm', 'host': 'codex', 'model': 'm', 'effort': 'low'}], 'arms': {'a': {'skills': str(HERE.parents[1] / 'skills')}},
                'env': {'codex': ['FIELD_TEST_KEY']}}
        case = case or runner.cases(['sibling'])[0]
        with mock.patch.object(runner, 'Sandbox', Fake), mock.patch.dict('os.environ', FIELD_TEST_KEY='hunter2-hunter2'):
            return runner.trial(spec, Path(out), case, {'case': case.id, 'model': 'm', 'arm': 'a', 'repeat': 0})

    def test_a_provider_error_is_never_a_score(self):
        failed = lines({'type': 'turn.failed', 'error': 'overloaded'})
        routine = next(case for case in runner.cases(['routing']) if case.skill == 'none')
        for case in (None, routine):
            with tempfile.TemporaryDirectory() as out:
                self.assertEqual(self.run_trial(out, failed, 1, case)['status'], 'agent_error')
                self.assertEqual(self.run_trial(out, failed, 1, case)['status'], 'agent_error')
                self.assertEqual(len(list(Path(out).glob('*--failed-1/result.json'))), 1)

    def test_a_routine_request_that_opened_nothing_passes(self):
        routine = next(case for case in runner.cases(['routing']) if case.skill == 'none')
        with tempfile.TemporaryDirectory() as out:
            seen = self.run_trial(out, lines({'type': 'turn.completed'}), case=routine)
            self.assertEqual((seen['status'], seen['passed']), ('routed', True))

    def test_a_grader_that_fails_gives_no_score(self):
        with tempfile.TemporaryDirectory() as out:
            self.assertEqual(self.run_trial(out, lines({'type': 'turn.completed'}), grade=RuntimeError('grade.py exited 1'))['status'], 'grade_error')
            self.assertTrue(self.run_trial(out, lines({'type': 'turn.completed'}), grade={'passed': True})['passed'])

    def test_a_credential_never_reaches_the_disk(self):
        said = {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'it is hunter2-hunter2'}}
        with tempfile.TemporaryDirectory() as out:
            self.run_trial(out, lines(said, {'type': 'turn.completed'}), grade={'passed': True})
            written = ''.join(path.read_text() for path in Path(out).rglob('*') if path.is_file())
        self.assertNotIn('hunter2-hunter2', written)
        self.assertIn('[FIELD_TEST_KEY]', written)


class Results(unittest.TestCase):
    def test_exact_test(self):
        self.assertEqual(runner.sign_flip([0, 0]), 1.0)
        self.assertEqual(runner.sign_flip([1] * 6), 2 / 64)
        self.assertEqual(runner.sign_flip([1, -1]), 1.0)
        self.assertAlmostEqual(runner.sign_flip([1 / 3] * 40), 2 / 2 ** 40)

    def write_run(self, root, rows, arms='x'):
        root = Path(root)
        root.mkdir(exist_ok=True)
        (root / 'run.json').write_text(json.dumps({'image': 'i', 'arms': arms, 'spec': {'models': []}}))
        for index, (case, arm, repeat, passed, status) in enumerate(rows):
            (root / str(index)).mkdir()
            (root / str(index) / 'result.json').write_text(json.dumps({'case': case, 'model': 'm', 'arm': arm, 'repeat': repeat, 'passed': passed,
                                                                       'tokens': 10, 'seconds': 1, 'cost_usd': 0.5, 'status': status}))
        return root

    def printed(self, *directories):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            runner.report(directories)
        return output.getvalue()

    def test_report_pairs_by_case_and_model(self):
        with tempfile.TemporaryDirectory() as root:
            text = self.printed(self.write_run(root, [
                ('f/c', 'old', 0, False, 'graded'), ('f/c', 'old', 1, True, 'graded'), ('f/c', 'new', 0, True, 'graded'),
                ('f/c', 'new', 1, True, 'graded'), ('f/c', 'new', 1, False, 'agent_error'), ('f/d', 'other', 0, False, 'agent_error')]))
        self.assertIn('old against new: 1 case and model pairs, 0 better, 1 worse, mean -0.50', text)
        self.assertRegex(text, r'new +m +2/2 .* \$1.50  1 agent_error, 2 graded')
        self.assertRegex(text, r'other +m +0/0 .* 1 agent_error')

    def test_runs_pool_only_when_they_match(self):
        with tempfile.TemporaryDirectory() as root:
            first = self.write_run(Path(root) / '1', [('f/c', 'old', 0, True, 'graded')])
            second = self.write_run(Path(root) / '2', [('f/d', 'new', 0, True, 'graded')])
            self.assertIn('no case and model in common', self.printed(first, second))
            changed = self.write_run(Path(root) / '3', [('f/e', 'old', 0, True, 'graded')], arms='y')
            for pair in ((first, first), (first, changed)):
                with self.assertRaises(SystemExit):
                    self.printed(*pair)


if __name__ == '__main__':
    unittest.main()
