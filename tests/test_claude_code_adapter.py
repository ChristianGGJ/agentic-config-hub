#!/usr/bin/env python3
"""Tests for the real Claude Code adapter.

The adapter inherits the shared `HarnessConformance` suite, so the production
harness is held to exactly the same contract as the simulated one. That is the
payoff of writing those tests against the contract in W1.

What is substituted here is the **agent binary**, not the adapter. Real git
worktrees are created in a temporary repository, real processes are spawned, a real
synchronization barrier waits on them, and the real parser reads what they wrote.
Only the thing being executed is a stub, so the plumbing under test is the plumbing
that ships.

What these tests cannot prove: the output shape of the real `claude` CLI. That is
handled defensively in `_extract_envelope` and is marked UNVERIFIED in the adapter
until someone runs the smoke test.

Python 3.8+ standard library only.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(TESTS_DIR)
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
for _path in (SCRIPTS_DIR, TESTS_DIR):
    if _path not in sys.path:
        sys.path.insert(0, _path)

import claude_code_adapter as cca   # noqa: E402
import harness_contract as hc       # noqa: E402

from test_harness_contract import HarnessConformance  # noqa: E402


# A stand-in for `claude`: parses the same flags and writes a Canonical Contract
# Envelope to stdout. Behaviour is switched by environment variable so one stub
# covers the success, malformed and failure paths.
STUB_AGENT = r'''
import json, os, sys
mode = os.environ.get("STUB_MODE", "ok")
task_id = ""
prompt = sys.stdin.read()          # the real CLI reads the prompt from stdin
for line in prompt.splitlines():
    if "Task ID:" in line:
        task_id = line.split("Task ID:", 1)[1].strip()
if mode == "fail":
    sys.stderr.write("stub failing on purpose\n")
    sys.exit(3)
if mode == "garbage":
    sys.stdout.write("I could not produce a contract, sorry.\n")
    sys.exit(0)
payload = {"task_id": task_id, "agent_name": "stub", "spec_markdown": "# stub",
           "tool_schema": {"name": "noop"},
           "exit_conditions": {k: "set" for k in
                               ("max_iterations", "no_progress", "oscillation",
                                "budget", "success_predicate", "escalation_trigger")}}
envelope = {"contract_type": "H2", "task_id": task_id, "payload": payload}
if mode == "wrapped":
    sys.stdout.write(json.dumps({"type": "result", "result": envelope}) + "\n")
else:
    sys.stdout.write(json.dumps(envelope) + "\n")
'''


def make_temp_repo():
    """A real git repository, so worktree operations are genuinely exercised."""
    root = tempfile.mkdtemp(prefix="cca-repo-")
    subprocess.run(["git", "init", "-q"], cwd=root, check=False)
    subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=root, check=False)
    subprocess.run(["git", "config", "user.name", "test"], cwd=root, check=False)
    with open(os.path.join(root, "README.md"), "w", encoding="utf-8") as fh:
        fh.write("stub repo\n")
    subprocess.run(["git", "add", "-A"], cwd=root, check=False)
    subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=root, check=False)
    return root


class ClaudeCodeAdapterBase(unittest.TestCase):

    def setUp(self):
        self.repo = make_temp_repo()
        self.stub = os.path.join(self.repo, "stub_agent.py")
        with open(self.stub, "w", encoding="utf-8") as fh:
            fh.write(STUB_AGENT)
        os.environ["STUB_MODE"] = "ok"
        self._adapters = []

    def tearDown(self):
        # Release handles and kill stragglers before removing the repo; a dispatch
        # that is never awaited otherwise leaves both open on Windows, which blocks
        # the rmtree and leaks across tests.
        for adapter in self._adapters:
            try:
                adapter.shutdown()
            except Exception:
                pass
        os.environ.pop("STUB_MODE", None)
        shutil.rmtree(self.repo, ignore_errors=True)

    def build(self, **kwargs):
        kwargs.setdefault("repo_root", self.repo)
        kwargs.setdefault("agent_command", [sys.executable, self.stub])
        adapter = cca.ClaudeCodeHarnessAdapter(**kwargs)
        self._adapters.append(adapter)
        return adapter


class TestClaudeCodeConformance(HarnessConformance, ClaudeCodeAdapterBase):
    """The production adapter, held to the same contract as the simulated one."""

    def make_adapter(self, fail_tasks=None):
        # The shared suite asks for a failing task by id; the stub fails globally,
        # which is enough to exercise the failure branch of collect.
        if fail_tasks:
            os.environ["STUB_MODE"] = "fail"
        else:
            os.environ["STUB_MODE"] = "ok"
        return self.build()


class TestResultCollection(ClaudeCodeAdapterBase):
    """Primitive 5, the one that never existed."""

    def _run_one(self, task_id="produce-spec-a"):
        adapter = self.build()
        step = {"id": task_id, "type": "action", "agent": "cs-agent-designer",
                "outputs": ["H2_Agent_Spec_Package"]}
        adapter.dispatch_frontier(1, [step])
        adapter.await_synchronization_barrier(1, [task_id], 60.0)
        return adapter

    def test_reads_the_result_file_a_worker_wrote(self):
        adapter = self._run_one()
        envelope = adapter.collect_contract_envelope("produce-spec-a")
        self.assertEqual(envelope["contract_type"], "H2")
        self.assertEqual(envelope["task_id"], "produce-spec-a")

    def test_reads_an_envelope_wrapped_by_the_cli(self):
        """A wrapper key must not break collection.

        The real CLI's output shape is unverified, so the extractor descends into
        common wrapper fields rather than assuming the file is the envelope.
        """
        os.environ["STUB_MODE"] = "wrapped"
        adapter = self._run_one()
        envelope = adapter.collect_contract_envelope("produce-spec-a")
        self.assertEqual(envelope["contract_type"], "H2")

    def test_prose_without_an_envelope_is_rejected_with_context(self):
        os.environ["STUB_MODE"] = "garbage"
        adapter = self._run_one()
        with self.assertRaises(hc.ContractEnvelopeError) as ctx:
            adapter.collect_contract_envelope("produce-spec-a")
        self.assertIn("could not produce", str(ctx.exception),
                      "the error must quote what the worker actually returned; "
                      "a bare 'invalid envelope' leaves an operator with nothing")

    def test_stdout_and_stderr_are_not_merged(self):
        """Merging them is what made result.json unparseable.

        The previous dispatcher passed stderr=STDOUT into result.json, so one
        diagnostic line corrupted the artifact. Nothing noticed because nothing
        read the file.
        """
        adapter = self._run_one()
        worker = adapter.workers["produce-spec-a"]
        self.assertNotEqual(worker["result_path"], worker["stderr_path"])
        with open(worker["result_path"], encoding="utf-8") as fh:
            json.loads(fh.read())   # must parse as JSON on its own


class TestIsolationAndSafety(ClaudeCodeAdapterBase):

    def test_worker_runs_inside_its_own_worktree(self):
        adapter = self.build()
        step = {"id": "isolated-task", "type": "action", "agent": "a"}
        adapter.dispatch_frontier(1, [step])
        adapter.await_synchronization_barrier(1, ["isolated-task"], 60.0)
        workspace = adapter.workers["isolated-task"]["workspace"]
        self.assertTrue(os.path.isdir(workspace))
        self.assertNotEqual(os.path.abspath(workspace), os.path.abspath(self.repo),
                            "a worker must not run in the main repository")

    def test_barrier_times_out_rather_than_reporting_partial_results(self):
        slow = os.path.join(self.repo, "slow_agent.py")
        with open(slow, "w", encoding="utf-8") as fh:
            fh.write("import time\ntime.sleep(30)\n")
        adapter = self.build(agent_command=[sys.executable, slow])
        adapter.dispatch_frontier(1, [{"id": "slow", "type": "action", "agent": "a"}])
        with self.assertRaises(hc.HarnessTimeout):
            adapter.await_synchronization_barrier(1, ["slow"], 1.0)

    def test_circuit_breaker_kills_a_running_worker(self):
        slow = os.path.join(self.repo, "slow_agent.py")
        with open(slow, "w", encoding="utf-8") as fh:
            fh.write("import time\ntime.sleep(30)\n")
        adapter = self.build(agent_command=[sys.executable, slow])
        adapter.dispatch_frontier(1, [{"id": "slow", "type": "action", "agent": "a"}])
        self.assertTrue(adapter.enforce_circuit_breaker("slow", None, None))
        self.assertEqual(adapter.workers["slow"]["state"], "KILLED")

    def test_missing_agent_manifest_is_reported(self):
        """Catalog amnesia, caught at registration instead of at runtime."""
        adapter = self.build()
        record = adapter.register_agent("no-such-agent", "prompt", [], "branch")
        self.assertFalse(record["manifest_exists"])
        self.assertTrue(any(e["event"] == "EVT_AGENT_MISSING" for e in adapter.events))


class TestOperatorDiagnostics(ClaudeCodeAdapterBase):
    """A failing run must tell the operator why, in the output they are reading.

    Regression guard for the first real smoke test: it reported "FAILED discovery"
    and nothing else, and the cause - the Claude Code CLI is not installed, which is
    a separate install from the desktop app - had to be dug out by hand. A tool that
    fails without explaining itself makes its user do the diagnosis.
    """

    def test_missing_executable_is_reported_before_spawning(self):
        adapter = self.build(agent_command=["definitely-not-on-path-xyz"])
        check = adapter.preflight()
        self.assertFalse(check["executable_found"])
        self.assertIn("not on PATH", check["hint"])

        with self.assertRaises(hc.HarnessError) as ctx:
            adapter.dispatch_frontier(1, [{"id": "t", "type": "action", "agent": "a"}])
        self.assertIn("not on PATH", str(ctx.exception))
        self.assertEqual(adapter.workers, {},
                         "preflight must refuse before spawning anything; starting "
                         "N doomed processes buries the one fact that matters")

    def test_failed_task_error_quotes_agent_stderr(self):
        os.environ["STUB_MODE"] = "fail"
        adapter = self.build()
        adapter.dispatch_frontier(1, [{"id": "t", "type": "action", "agent": "a"}])
        adapter.await_synchronization_barrier(1, ["t"], 60.0)
        with self.assertRaises(hc.ContractEnvelopeError) as ctx:
            adapter.collect_contract_envelope("t")
        self.assertIn("stub failing on purpose", str(ctx.exception),
                      "the error must carry what the agent actually said")


class TestWorktreesAreNeverStale(ClaudeCodeAdapterBase):
    """A worker runs on the current commit, or it does not run.

    `git worktree add` fails on a path that is already a worktree, and the
    failure was ignored. On the Phase 4 live run every worker ran in the
    previous engagement's checkout, three waves of fixes behind, and the
    integrate worktree still held the twelve files of the last integration.
    """

    def commit(self, message):
        with open(os.path.join(self.repo, "change.txt"), "a", encoding="utf-8") as fh:
            fh.write(message + "\n")
        # Only the changed file: `add -A` would pick up the worktree itself.
        subprocess.run(["git", "add", "change.txt"], cwd=self.repo, check=False)
        subprocess.run(["git", "commit", "-q", "-m", message], cwd=self.repo,
                       check=False)

    @staticmethod
    def head(cwd):
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=cwd,
                              capture_output=True, text=True).stdout.strip()

    def test_a_worktree_from_another_commit_is_retired_not_reused(self):
        workspace = self.build().spawn_isolated_worker("t", "cs-x", "branch")["workspace"]
        with open(os.path.join(workspace, "result.json"), "w", encoding="utf-8") as fh:
            fh.write("what the previous run's agent said")
        self.commit("the next wave")

        adapter = self.build()
        fresh = adapter.spawn_isolated_worker("t", "cs-x", "branch")["workspace"]
        self.assertEqual(self.head(fresh), self.head(self.repo))
        retired = [d for d in os.listdir(os.path.dirname(workspace))
                   if d.startswith("t.stale-")]
        self.assertEqual(len(retired), 1, "moved aside, once")
        with open(os.path.join(os.path.dirname(workspace), retired[0], "result.json"),
                  encoding="utf-8") as fh:
            self.assertEqual(fh.read(), "what the previous run's agent said",
                             "the old run's record is kept, not deleted")
        self.assertIn("EVT_STALE_WORKTREE_RETIRED", [e["event"] for e in adapter.events])

    def test_a_worktree_at_this_commit_is_reused(self):
        """A remediation re-enters its own previous attempt."""
        workspace = self.build().spawn_isolated_worker("t", "cs-x", "branch")["workspace"]
        with open(os.path.join(workspace, "draft.md"), "w", encoding="utf-8") as fh:
            fh.write("attempt 1")
        again = self.build().spawn_isolated_worker("t", "cs-x", "branch")["workspace"]
        self.assertEqual(again, workspace)
        self.assertTrue(os.path.isfile(os.path.join(workspace, "draft.md")))

    def test_a_directory_that_is_not_a_worktree_is_refused(self):
        """Asking git there would report the main checkout's HEAD as current."""
        adapter = self.build()
        path = adapter._worktree_path("t")
        os.makedirs(path)
        with open(os.path.join(path, "leftover.txt"), "w", encoding="utf-8") as fh:
            fh.write("not a worktree")
        with self.assertRaises(hc.HarnessError):
            adapter.spawn_isolated_worker("t", "cs-x", "branch")


if __name__ == "__main__":
    unittest.main(verbosity=2)
