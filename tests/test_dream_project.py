import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / 'skills/dream/scripts/project_rollout.py'


def event(kind, **payload):
    return json.dumps({'type': kind, 'payload': payload}) + '\n'


def message(text, channel='final'):
    return event('response_item', type='message', channel=channel, role='assistant',
                 content=[{'type': 'output_text', 'text': text}])


class ProjectionTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.file = Path(temp.name) / 'session.jsonl'

    def project(self, *args):
        return subprocess.run([sys.executable, SCRIPT, self.file, '--cwd', '/a', *args],
                              capture_output=True, text=True)

    def test_resume(self):
        prefix = (event('session_meta', id='s', cwd='/a') + message('visible')
                  + event('event_msg', type='agent_message', message='visible')
                  + message('private', 'analysis') + event('turn_context', cwd='/b') + message('other'))
        suffix = message('still elsewhere') + event('turn_context', cwd='/a') + message('correction')
        self.file.write_text(prefix + suffix[:9])
        first = self.project()
        self.assertEqual(first.returncode, 0, first.stderr)
        row, end = map(json.loads, first.stdout.splitlines())
        self.assertEqual((row['session'], row['line'], row['text']), ('s', 2, 'visible'))
        self.assertTrue(end['partial_tail'])
        self.file.write_text(prefix + suffix)
        again = self.project('--after', end['checkpoint'])
        self.assertEqual(again.returncode, 0, again.stderr)
        row, end = map(json.loads, again.stdout.splitlines())
        self.assertEqual(row['text'], 'correction')
        self.assertFalse(end['partial_tail'])
        self.file.write_text(prefix.replace('visible', 'changed') + suffix)
        changed = self.project('--after', end['checkpoint'])
        self.assertNotEqual(changed.returncode, 0)
        self.assertEqual(changed.stdout, '')

    def test_invalid_position(self):
        self.file.write_text(event('session_meta', id='s', cwd='/a') + message('visible'))
        for flags in [('--after', '0:bad'), ('--from-line', '999')]:
            result = self.project(*flags)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, '')

    def test_fork_and_invalid_input(self):
        self.file.write_text(event('session_meta', id='child', cwd='/a', history_base={'id': 's'})
                             + message('inherited') + message('original'))
        self.assertNotEqual(self.project().returncode, 0)
        own = self.project('--from-line', '3')
        self.assertEqual(own.returncode, 0, own.stderr)
        self.assertNotIn('inherited', own.stdout)
        self.assertIn('original', own.stdout)
        self.file.write_text(event('session_meta', id='s', cwd='/a') + 'broken\n' + message('missing'))
        invalid = self.project()
        self.assertNotEqual(invalid.returncode, 0)
        self.assertNotIn('checkpoint', invalid.stdout)
