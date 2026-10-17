#!/usr/bin/env python3
"""Tests for the registration-drift and spawn-tool checks of validate_repo.py.

The spawn-tool check is proven against temporary agent folders (it can fail and
pass); the drift check is proven against the real tree (it passes).
"""

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_CONTRACT_EXEMPT = {
    "C2": "unittest module, not a CLI tool",
    "C3": "unittest module, not a CLI tool",
}

REPO_ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location(
    "validate_repo", str(REPO_ROOT / "scripts" / "validate_repo.py"))
validate_repo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validate_repo)


def write_agent(root, name, role, tools):
    agents = root / "agents"
    agents.mkdir(exist_ok=True)
    tool_list = ", ".join('"%s"' % t for t in tools)
    (agents / ("%s.md" % name)).write_text(
        '---\nname: "%s"\nrole: "%s"\ntools: [%s]\n---\n\nBody.\n' % (name, role, tool_list),
        encoding="utf-8")


class SpawnToolTests(unittest.TestCase):
    def check(self, agents):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, role, tools in agents:
                write_agent(root, name, role, tools)
            return validate_repo.check_spawn_tool(root)

    def test_zero_spawners_fails(self):
        passed, res = self.check([("cs-a", "orchestrator", ["read"]),
                                  ("cs-b", "implementation", ["read"])])
        self.assertFalse(passed)
        self.assertEqual(res["holders"], [])

    def test_one_orchestrator_spawner_passes(self):
        passed, res = self.check([("cs-a", "orchestrator", ["read", "agent_spawn"]),
                                  ("cs-b", "implementation", ["read"])])
        self.assertTrue(passed)
        self.assertEqual(res["holders"], ["cs-a.md"])

    def test_two_spawners_fails(self):
        passed, res = self.check([("cs-a", "orchestrator", ["agent_spawn"]),
                                  ("cs-b", "orchestrator", ["agent_spawn"])])
        self.assertFalse(passed)
        self.assertEqual(len(res["holders"]), 2)

    def test_non_orchestrator_spawner_fails(self):
        passed, res = self.check([("cs-b", "implementation", ["read", "agent_spawn"])])
        self.assertFalse(passed)
        self.assertTrue(res["count_ok"])
        self.assertTrue(any(a["error"] for a in res["agents"]))

    def test_real_tree_has_one_orchestrator_spawner(self):
        passed, res = validate_repo.check_spawn_tool(REPO_ROOT)
        self.assertTrue(passed, res)
        self.assertEqual(res["holders"], ["cs-agentic-system-architect.md"])


class RegistrationTests(unittest.TestCase):
    def test_real_tree_has_no_drift(self):
        passed, res = validate_repo.check_registration(REPO_ROOT)
        self.assertTrue(passed, res)
        self.assertTrue(res)

    def test_missing_compiler_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            passed, res = validate_repo.check_registration(Path(tmp))
        self.assertFalse(passed)


REPORT = "/tmp/compile-report.json"


def compiler_output(drift, errors=None):
    return json.dumps({"report": REPORT, "drift": drift, "errors": errors or []})


class RegistrationCompilerTests(unittest.TestCase):
    """check_registration with the compiler run mocked."""

    def run_check(self, code, stdout, compiled=()):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_agent(root, "cs-a", "orchestrator", ["read"])
            (root / "scripts").mkdir()
            (root / "scripts" / "agent_compiler.py").write_text("", encoding="utf-8")
            for rel in compiled:
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("x", encoding="utf-8")
            original = validate_repo.run_command
            validate_repo.run_command = lambda cmd, capture_output=True: (code, stdout, "")
            try:
                return validate_repo.check_registration(root)
            finally:
                validate_repo.run_command = original

    def test_report_only_drift_passes(self):
        out = compiler_output([{"path": REPORT, "state": "missing"}])
        passed, res = self.run_check(1, out)
        self.assertTrue(passed, res)

    def test_only_report_missing_helper(self):
        self.assertTrue(validate_repo.only_report_missing(
            compiler_output([{"path": REPORT, "state": "missing"}])))
        self.assertFalse(validate_repo.only_report_missing("not json"))

    def test_report_missing_plus_drifted_output_fails(self):
        out = compiler_output([{"path": REPORT, "state": "missing"},
                               {"path": ".claude/agents/cs-a.md", "state": "changed"}])
        passed, res = self.run_check(1, out)
        self.assertFalse(passed)

    def test_compiler_error_fails(self):
        out = compiler_output([{"path": REPORT, "state": "missing"}], errors=["boom"])
        passed, res = self.run_check(1, out)
        self.assertFalse(passed)
        passed, res = self.run_check(2, "")
        self.assertFalse(passed)

    def test_clean_exit_passes(self):
        passed, res = self.run_check(0, compiler_output([]))
        self.assertTrue(passed, res)

    def test_dead_seed_path_is_gone(self):
        src = (REPO_ROOT / "scripts" / "validate_repo.py").read_text(encoding="utf-8")
        self.assertNotIn("harness/" + "compile-report.json", src)
        self.assertNotIn("shutil", src)

    def test_orphan_compiled_claude_agent_fails(self):
        passed, res = self.run_check(0, compiler_output([]),
                                     compiled=[".claude/agents/cs-ghost.md"])
        self.assertFalse(passed)
        self.assertTrue(any("cs-ghost" in r["error"] for r in res))

    def test_orphan_compiled_dot_agents_fails(self):
        passed, res = self.run_check(0, compiler_output([]),
                                     compiled=[".agents/agents/cs-ghost.md"])
        self.assertFalse(passed)

    def test_compiled_agents_with_sources_pass(self):
        passed, res = self.run_check(0, compiler_output([]),
                                     compiled=[".claude/agents/cs-a.md",
                                               ".agents/agents/cs-a.md"])
        self.assertTrue(passed, res)


CONTRACT = """# Spawn contract

## 1. Who may spawn

| Agent | May spawn | What |
|---|---|---|
| `%s` | **Yes** | Workers |
| every other `cs-*` agent | **No** | Nothing |

## 2. Depth
"""


class SpawnContractTests(unittest.TestCase):
    def check(self, named):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_agent(root, "cs-a", "orchestrator", ["agent_spawn"])
            context = root / "context"
            context.mkdir()
            (context / "spawn-contract.md").write_text(CONTRACT % named, encoding="utf-8")
            return validate_repo.check_spawn_tool(root)

    def test_holder_named_in_contract_passes(self):
        passed, res = self.check("cs-a")
        self.assertTrue(passed, res)

    def test_holder_not_named_in_contract_fails(self):
        passed, res = self.check("cs-other")
        self.assertFalse(passed)
        self.assertTrue(any("spawn-contract" in a["error"] for a in res["agents"]))

    def test_allowed_spawners_ignore_no_rows(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "context").mkdir()
            (root / "context" / "spawn-contract.md").write_text(
                CONTRACT % "cs-a", encoding="utf-8")
            self.assertEqual(validate_repo.read_allowed_spawners(root), ["cs-a"])


if __name__ == "__main__":
    sys.exit(unittest.main())
