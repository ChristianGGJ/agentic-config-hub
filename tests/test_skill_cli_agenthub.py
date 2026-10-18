"""Regression tests for the script contract of the agenthub scripts (C3 --json, C4 ASCII output).

Run: py -B tests/test_skill_cli_agenthub.py

The skills root comes from the environment variable HUB_SKILLS_DIR and defaults to
<repository>/skills. The scripts are never imported: every check runs them as subprocesses
with sys.executable, under a cp1252 stdout, inside a fresh temporary directory that holds
every input the tool needs. git is never run and nothing is written inside the repository.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.environ.get("HUB_SKILLS_DIR") or os.path.join(REPO, "skills")
SCRIPTS = os.path.join(SKILLS_DIR, "agenthub", "scripts")

# The C3 list: every script of the scope must accept --json.
C3_TOOLS = [
    "board_manager.py",
    "dag_analyzer.py",
    "dry_run.py",
    "hub_init.py",
    "result_ranker.py",
    "session_manager.py",
]
# Tools with a --demo mode that prints fixed text and touches no file or git state.
DEMO_TOOLS = [t for t in C3_TOOLS if t != "dry_run.py"]


def run_tool(tool, args, cwd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="cp1252")
    proc = subprocess.run(
        [sys.executable, os.path.join(SCRIPTS, tool)] + list(args),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=cwd, timeout=120,
    )
    return proc.returncode, proc.stdout, proc.stderr


class AgenthubCliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="agenthub-cli-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make_repo_marker(self):
        """A fake .git folder: hub_init only checks that it exists and reads HEAD."""
        os.makedirs(os.path.join(self.tmp, ".git"))
        with open(os.path.join(self.tmp, ".git", "HEAD"), "w") as handle:
            handle.write("ref: refs/heads/main\n")

    def json_of(self, tool, args, expected_code=0):
        code, out, err = run_tool(tool, args, self.tmp)
        self.assertEqual(code, expected_code, "%s %s exit %d, stderr: %r" % (tool, args, code, err[-300:]))
        try:
            return json.loads(out.decode("ascii"))
        except ValueError:
            self.fail("%s %s stdout is not one JSON value: %r" % (tool, args, out[:300]))

    def test_help_is_ascii_and_lists_json(self):
        for tool in C3_TOOLS:
            code, out, err = run_tool(tool, ["--help"], self.tmp)
            self.assertEqual(code, 0, "%s --help exit %d: %r" % (tool, code, err[-300:]))
            self.assertTrue(all(b < 128 for b in out + err), "%s --help is not ASCII" % tool)
            self.assertIn(b"--json", out, "%s --help does not list --json" % tool)

    def test_demo_text_is_ascii(self):
        for tool in DEMO_TOOLS:
            code, out, err = run_tool(tool, ["--demo"], self.tmp)
            self.assertEqual(code, 0, "%s --demo exit %d: %r" % (tool, code, err[-300:]))
            self.assertTrue(all(b < 128 for b in out + err), "%s --demo is not ASCII" % tool)

    def test_demo_json(self):
        for tool in DEMO_TOOLS:
            data = self.json_of(tool, ["--demo", "--json"])
            self.assertTrue(data.get("demo"), tool)
            self.assertTrue(data.get("output"), tool)

    def test_dry_run_json(self):
        code, out, err = run_tool("dry_run.py", ["--json"], self.tmp)
        self.assertIn(code, (0, 1), "dry_run.py --json exit %d: %r" % (code, err[-300:]))
        data = json.loads(out.decode("ascii"))
        self.assertEqual(code, 0 if data["passed"] else 1)
        self.assertEqual(len(data["sections"]), 6)

    def test_session_lifecycle_json(self):
        self.make_repo_marker()
        init = self.json_of("hub_init.py", ["--task", "regression task", "--agents", "2", "--json"])
        self.assertEqual(init["state"], "init")
        sid = init["session_id"]
        self.assertTrue(os.path.isdir(os.path.join(self.tmp, ".agenthub", "sessions", sid)))

        listing = self.json_of("session_manager.py", ["--list", "--json"])
        self.assertEqual([s["session_id"] for s in listing["sessions"]], [sid])
        status = self.json_of("session_manager.py", ["--status", sid, "--json"])
        self.assertEqual(status["state"]["state"], "init")
        moved = self.json_of("session_manager.py", ["--update", sid, "--state", "running", "--json"])
        self.assertEqual((moved["from"], moved["to"]), ("init", "running"))

        channels = self.json_of("board_manager.py", ["--list", "--json"])
        self.assertEqual([c["channel"] for c in channels["channels"]], ["dispatch", "progress", "results"])
        posted = self.json_of("board_manager.py", ["--post", "--channel", "results", "--author", "agent-1",
                                                   "--message", "done", "--json"])
        self.assertEqual(posted["channel"], "results")
        read = self.json_of("board_manager.py", ["--read", "results", "--json"])
        self.assertEqual(len(read["posts"]), 1)

    def test_errors_are_json_with_exit_1(self):
        cases = [
            ("board_manager.py", ["--read", "nowhere", "--json"]),
            ("session_manager.py", ["--status", "no-such-session", "--json"]),
            ("hub_init.py", ["--json"]),
            ("result_ranker.py", ["--json"]),
            ("dag_analyzer.py", ["--status", "--json"]),
        ]
        for tool, args in cases:
            data = self.json_of(tool, args, expected_code=1)
            self.assertIn("error", data, "%s %s" % (tool, args))
            self.assertIsInstance(data["error"], str)


if __name__ == "__main__":
    unittest.main()
