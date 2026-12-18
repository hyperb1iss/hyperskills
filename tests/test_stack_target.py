import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/git/scripts/check_stack.py"
BASE = "41@" + "a" * 40
TOP = "42@" + "b" * 40


class StackTargetTest(unittest.TestCase):
    def check(self, *args, members=(41, 42)):
        # PR 42 belongs to stack 7, but stack 42 contains unrelated work.
        responses = {
            "stacks/7": {"pull_requests": [{"number": n} for n in members]},
            "stacks/42": {"pull_requests": [{"number": 99}]},
            "pulls/40": {"merged": True},
        }
        for number, digit in [(41, "a"), (42, "b"), (43, "c"), (99, "d")]:
            responses[f"pulls/{number}"] = {
                "merged": False,
                "state": "open",
                "head": {"sha": digit * 40},
            }
        with tempfile.TemporaryDirectory() as tmp:
            gh = Path(tmp) / "gh"
            gh.write_text(
                "#!/bin/sh\n"
                '[ "$#" = 2 ] && [ "$1" = api ] || exit 2\n'
                'case "$2" in\n'
                + "".join(
                    f"  'repos/{{owner}}/{{repo}}/{key}') echo '{json.dumps(value)}' ;;\n"
                    for key, value in responses.items()
                )
                + "  *) exit 1 ;;\nesac\n"
            )
            gh.chmod(0o700)
            return subprocess.run(
                [sys.executable, SCRIPT, *args],
                env={"PATH": tmp},
                text=True,
                capture_output=True,
                check=False,
            )

    def test_whole_stack_uses_stack_number_even_when_pr_number_collides(self):
        checked = self.check("7", BASE, TOP, members=(40, 41, 42))
        self.assertEqual(checked.returncode, 0, checked.stderr)
        self.assertIn("whole stack 7", checked.stdout)
        self.assertNotEqual(self.check("42", BASE, TOP).returncode, 0)

    def test_unapproved_tip_requires_explicit_prefix(self):
        whole = self.check("7", BASE, TOP, members=(41, 42, 43))
        self.assertNotEqual(whole.returncode, 0)
        self.assertEqual(whole.stdout, "")
        prefix = self.check("--prefix", "7", BASE, TOP, members=(41, 42, 43))
        self.assertEqual(prefix.returncode, 0, prefix.stderr)
        self.assertIn("stack 7 through PR 42", prefix.stdout)
        self.assertIn("interactive", prefix.stdout)

    def test_moved_head_wrong_order_missing_parent_or_failed_lookup(self):
        for args in [
            ("7", BASE, "42@" + "c" * 40),
            ("7", TOP, BASE),
            ("--prefix", "7", TOP),
            ("8", BASE, TOP),
        ]:
            with self.subTest(args=args):
                result = self.check(*args)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
