#!/usr/bin/env python3
"""HUMAN GATE conformance suite.

Encodes criteria C1-C6 of:
    documentation/delivery/fase-3-wave-1-gate-governance.md

Written in Wave 1, red on purpose, as the machine-checkable definition of "the runner
honours its own approval gates" - so the implementation had an unambiguous target
rather than prose to interpret. Green since Wave 5a.

C7 (schema migration) is not covered here: it was demonstrated against the real ledger,
which was rebuilt to schema v2 with all 22 committed_contracts checksums verified
intact against a pre-migration backup.

Every subprocess test runs against a temporary database. A conformance test must not
read or mutate production state: recording one approval by hand in the real ledger
flips the expected exit code from 2 to 0 and the suite then fails for the wrong reason.

Python 3.8+ standard library only. ASCII output only.
"""

import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
WORKFLOWS_DIR = os.path.join(REPO_ROOT, "workflows")

if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import workflow_runner  # noqa: E402


RE_JSON_BLOCK = re.compile(r"```json\s*(\{.*?\})\s*```", re.S)


def load_workflow(name):
    """Return the parsed workflow dict for workflows/<name>.md."""
    path = os.path.join(WORKFLOWS_DIR, name + ".md")
    with open(path, encoding="utf-8") as fh:
        content = fh.read()
    match = RE_JSON_BLOCK.search(content)
    if not match:
        raise AssertionError("no json block in %s" % path)
    return json.loads(match.group(1))


def gated_steps(workflow):
    return [s for s in workflow["steps"] if s.get("requires_approval") is True]


def build_dag(name):
    path = os.path.join(WORKFLOWS_DIR, name + ".md")
    with open(path, encoding="utf-8") as fh:
        return workflow_runner.WorkflowDAG(fh.read())


class TestGateFixturesAreRealAndBothPatternsExist(unittest.TestCase):
    """Guards the fixtures themselves. This class SHOULD pass today.

    If it fails, the workflows changed and the conformance criteria below need review
    before anyone tries to satisfy them.
    """

    def test_repo_declares_gates_over_irreversible_work(self):
        total_gates = 0
        total_irreversible = 0
        for fname in sorted(os.listdir(WORKFLOWS_DIR)):
            if not fname.endswith(".md") or fname == "README.md":
                continue
            wf = load_workflow(fname[:-3])
            total_gates += len(gated_steps(wf))
            total_irreversible += len(
                [s for s in wf["steps"] if s.get("irreversible") is True]
            )
        self.assertGreater(total_gates, 0, "no approval gates declared anywhere")
        self.assertGreater(total_irreversible, 0, "no irreversible steps declared")

    def test_both_gate_patterns_are_present(self):
        """Pattern A: a type=gate node. Pattern B: a self-gated irreversible action."""
        wf = load_workflow("team-development")
        by_id = {s["id"]: s for s in wf["steps"]}

        pattern_a = by_id["manifest-gate"]
        self.assertEqual(pattern_a.get("type"), "gate")
        self.assertTrue(pattern_a.get("requires_approval"))

        pattern_b = by_id["integrate"]
        self.assertEqual(pattern_b.get("type"), "action")
        self.assertTrue(pattern_b.get("requires_approval"))
        self.assertTrue(
            pattern_b.get("irreversible"),
            "integrate must stay irreversible; the C3 distinction depends on it",
        )


class TestC1FrontierSeparatesGatedSteps(unittest.TestCase):
    """C1 - get_frontier() must report gated steps separately from dispatchable ones."""

    def test_get_frontier_reports_awaiting_approval(self):
        dag = build_dag("team-development")

        # Everything up to the gate is done; the gate itself is not approved.
        completed = {"discovery", "component-inventory"}

        try:
            dispatchable, awaiting = dag.get_frontier(completed, approved=set())
        except TypeError as exc:
            self.fail(
                "C1 NOT IMPLEMENTED: get_frontier() does not accept an `approved` set "
                "and does not return (dispatchable, awaiting_approval). "
                "See fase-3-wave-1-gate-governance.md section 5. Underlying error: %s"
                % exc
            )

        awaiting_ids = {s["id"] for s in awaiting}
        dispatchable_ids = {s["id"] for s in dispatchable}

        self.assertIn(
            "manifest-gate",
            awaiting_ids,
            "C1: an unapproved gate must appear in awaiting_approval",
        )
        self.assertNotIn(
            "manifest-gate",
            dispatchable_ids,
            "C1: an unapproved gate must NOT be dispatchable",
        )

    def test_approved_gate_leaves_awaiting_set(self):
        dag = build_dag("team-development")
        completed = {"discovery", "component-inventory"}

        try:
            dispatchable, awaiting = dag.get_frontier(
                completed, approved={"manifest-gate"}
            )
        except TypeError as exc:
            self.fail("C1 NOT IMPLEMENTED: %s" % exc)

        self.assertNotIn(
            "manifest-gate",
            {s["id"] for s in awaiting},
            "C1: an approved gate must leave the awaiting set",
        )


class TestC2GatesNeverReachAHarness(unittest.TestCase):
    """C2 - no step awaiting approval may be compiled for any harness adapter."""

    def test_adapters_refuse_unapproved_gates(self):
        wf = load_workflow("team-development")
        gate = [s for s in wf["steps"] if s["id"] == "manifest-gate"][0]

        for adapter_name in ("ClaudeCodeHarnessAdapter", "AntigravityHarnessAdapter"):
            adapter_cls = getattr(workflow_runner, adapter_name, None)
            self.assertIsNotNone(
                adapter_cls, "adapter %s not found in workflow_runner" % adapter_name
            )
            adapter = adapter_cls()
            with self.assertRaises(
                Exception,
                msg=(
                    "C2 NOT IMPLEMENTED: %s compiled a dispatch for an unapproved "
                    "gate step instead of refusing it. A gate that reaches a harness "
                    "is a gate that has failed. See governance spec section 5."
                )
                % adapter_name,
            ):
                adapter.compile_dispatch([gate])


class TestC3ApprovalResolvesPerPattern(unittest.TestCase):
    """C3 - the two gate patterns resolve differently on approval.

    Pattern A (type=gate): approval completes the node -> SUCCEEDED.
    Pattern B (type=action + requires_approval): approval only unblocks dispatch; the
    work still has to run. Marking it SUCCEEDED would skip the integration entirely.
    """

    def test_resolution_helper_exists_and_branches_on_type(self):
        resolve = getattr(workflow_runner, "resolve_approved_step", None)
        if resolve is None:
            self.fail(
                "C3 NOT IMPLEMENTED: workflow_runner.resolve_approved_step(step) is "
                "missing. It must return 'SUCCEEDED' for a type=gate step and "
                "'DISPATCHED' for a self-gated action, per governance spec section 3."
            )

        wf = load_workflow("team-development")
        by_id = {s["id"]: s for s in wf["steps"]}

        self.assertEqual(
            resolve(by_id["manifest-gate"]),
            "SUCCEEDED",
            "C3: approving a type=gate node completes it",
        )
        self.assertEqual(
            resolve(by_id["integrate"]),
            "DISPATCHED",
            "C3: approving a self-gated action must dispatch the work, not skip it",
        )


class TestC4HeadlessExitCode(unittest.TestCase):
    """C4 - halting on a gate exits 2, distinguishable from success (0) and error (1)."""

    def test_exit_code_two_is_defined(self):
        code = getattr(workflow_runner, "EXIT_AWAITING_APPROVAL", None)
        if code is None:
            self.fail(
                "C4 NOT IMPLEMENTED: workflow_runner.EXIT_AWAITING_APPROVAL is missing. "
                "Halting on a gate must exit 2, not 0 and not 1. A wrapper that reads "
                "'awaiting approval' as failure gets patched to ignore it, which "
                "removes the gate. See governance spec section 7."
            )
        self.assertEqual(code, 2)

    def setUp(self):
        # Isolate from the repository's real ledger. Without this the test depends
        # on ambient approval state: recording one approval by hand flips the
        # expected exit code from 2 to 0 and the suite fails for the wrong reason.
        # A conformance test must not read, or be influenced by, production state.
        self._tmp = tempfile.mkdtemp(prefix="gate-conformance-")
        self.db_path = os.path.join(self._tmp, "test_state.db")

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def _run(self, *extra):
        workflow_path = os.path.join(WORKFLOWS_DIR, "team-development.md")
        return subprocess.run(
            [sys.executable, "-B", os.path.join(SCRIPTS_DIR, "workflow_runner.py"),
             "--workflow", workflow_path, "--harness", "json",
             "--db", self.db_path] + list(extra),
            cwd=REPO_ROOT, capture_output=True, text=True, timeout=120,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
        )

    def test_runner_halts_with_code_two_on_a_gated_workflow(self):
        # The frontier must actually reach manifest-gate: at the start of the
        # workflow it is `discovery`, which is not gated. Completing discovery and
        # component-inventory puts the gate on the frontier.
        proc = self._run("--completed", "discovery,component-inventory")
        self.assertEqual(
            proc.returncode, 2,
            "C4: a run reaching an unapproved gate must exit 2, got %d. "
            "stderr tail: %s" % (proc.returncode, proc.stderr[-400:]),
        )

    def test_runner_does_not_halt_when_no_gate_is_on_the_frontier(self):
        # The counterpart matters as much: exit 2 must mean "a gate is blocking",
        # not "this runner always exits 2". Without it, C4 would pass on a runner
        # that halted unconditionally.
        proc = self._run()
        self.assertEqual(
            proc.returncode, 0,
            "C4: a run whose frontier holds no gate must exit 0, got %d. "
            "stderr tail: %s" % (proc.returncode, proc.stderr[-400:]),
        )


class TestBatchedDecisionsAreRecordedInFull(unittest.TestCase):
    """Every decision the operator states must reach the ledger, or none must.

    `--approve` and `--reject` were plain single-value options, so argparse kept
    only the last occurrence: approving two gates in one command recorded one and
    discarded the other in silence. On a gate system the ledger diverging from
    what the operator believes they granted is the failure mode itself, so this
    is conformance, not ergonomics.

    The ledger is seeded with the contracts each gate reviews. An approval binds
    what the human saw (governance spec 6.2), so deciding on a gate whose
    inventory or audit verdict does not exist yet is refused by design. The
    audit verdict carries no risks here, so no --accept-risk is needed.
    """

    EXITS = {k: "declared" for k in ("max_iterations", "no_progress",
                                     "oscillation", "budget",
                                     "success_predicate", "escalation_trigger")}

    def setUp(self):
        self._tmp = tempfile.mkdtemp(prefix="gate-batch-")
        self.db_path = os.path.join(self._tmp, "test_state.db")
        self._seed()

    def _seed(self):
        persistence = workflow_runner.StatePersistenceEngine(db_path=self.db_path)
        try:
            contracts = [
                ("component-inventory", "H1",
                 {"components": [{"id": "C1", "assigned_role": "cs-agent-designer",
                                  "acceptance_criteria": [
                                      {"id": "AC1", "check": "file_exists",
                                       "target": "agents/cs-x.md"}]}],
                  "budget_total": 20, "budget_unit": "dispatches"}),
                ("design-agents", "H2",
                 {"agent_name": "cs-x", "spec_markdown": "# cs-x",
                  "tool_schema": {"name": "noop"},
                  "exit_conditions": dict(self.EXITS)}),
                ("engineer-prompts", "H3",
                 {"agent_name": "cs-x", "system_prompt": "p",
                  "eval_set": [{"input": "i", "expected": "o"}],
                  "baseline_scores": {"relevance": 0.9, "faithfulness": 0.9}}),
                ("security-audit", "H4",
                 {"target_component": "cs-x", "verdict": "PASS", "score": 100,
                  "findings": [], "remediation_hints": []}),
            ]
            for superstep, (task_id, ctype, payload) in enumerate(contracts, 1):
                persistence.register_tasks("team-development", superstep,
                                           [{"id": task_id}])
                ok, errors = persistence.stage_artifact(task_id, superstep, ctype,
                                                        payload)
                assert ok, "fixture rejected by staging: %s" % errors
                persistence.commit_superstep(superstep, [task_id])
        finally:
            persistence.close()

    def tearDown(self):
        shutil.rmtree(self._tmp, ignore_errors=True)

    def _run(self, *extra):
        workflow_path = os.path.join(WORKFLOWS_DIR, "team-development.md")
        return subprocess.run(
            [sys.executable, "-B", os.path.join(SCRIPTS_DIR, "workflow_runner.py"),
             "--workflow", workflow_path, "--db", self.db_path] + list(extra),
            cwd=REPO_ROOT, capture_output=True, text=True, timeout=120,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
        )

    def _recorded(self):
        if not os.path.exists(self.db_path):
            return []
        conn = sqlite3.connect(self.db_path)
        try:
            return conn.execute(
                "SELECT task_id, decision FROM approval_log "
                "ORDER BY approval_id;").fetchall()
        finally:
            conn.close()

    def test_two_approvals_in_one_command_are_both_recorded(self):
        proc = self._run("--approve", "manifest-gate", "--approve", "integrate",
                         "--approver", "demo-approver", "--rationale", "batch")
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        self.assertEqual(sorted(self._recorded()),
                         [("integrate", "APPROVED"),
                          ("manifest-gate", "APPROVED")])

    def test_the_same_id_approved_and_rejected_is_refused(self):
        """A contradiction is not resolved by precedence."""
        proc = self._run("--approve", "integrate", "--reject", "integrate",
                         "--approver", "demo-approver", "--rationale", "conflict")
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(self._recorded(), [],
                         "a contradictory command must record nothing")

    def test_an_unknown_id_records_nothing_at_all(self):
        """All-or-nothing: a typo must not leave half the batch applied."""
        proc = self._run("--approve", "manifest-gate", "--approve", "no-such-step",
                         "--approver", "demo-approver", "--rationale", "typo")
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(self._recorded(), [],
                         "the valid half of a rejected batch must not be written")

    def test_a_repeated_id_is_recorded_once(self):
        proc = self._run("--approve", "integrate", "--approve", "integrate",
                         "--approver", "demo-approver", "--rationale", "dup")
        self.assertEqual(proc.returncode, 0, proc.stderr[-400:])
        self.assertEqual(self._recorded(), [("integrate", "APPROVED")])


class TestC5ApprovalRecordIsWellFormed(unittest.TestCase):
    """C5 - approvals need a named approver; rejections need a rationale."""

    def _record_approval(self):
        fn = getattr(workflow_runner, "record_approval", None)
        if fn is None:
            self.fail(
                "C5 NOT IMPLEMENTED: workflow_runner.record_approval(...) is missing. "
                "See governance spec section 6.3."
            )
        return fn

    def test_anonymous_approval_is_refused(self):
        record = self._record_approval()
        with self.assertRaises(
            Exception, msg="C5: an approval with an empty approver must be refused"
        ):
            record(task_id="manifest-gate", decision="APPROVED", approver="")

    def test_rejection_without_rationale_is_refused(self):
        record = self._record_approval()
        with self.assertRaises(
            Exception, msg="C5: a REJECTED decision requires a rationale"
        ):
            record(
                task_id="manifest-gate",
                decision="REJECTED",
                approver="human-reviewer",
                rationale=None,
            )


class TestC6ApprovalIsBoundToContent(unittest.TestCase):
    """C6 - an approval authorises specific content, not a step name.

    Without this, a system can present one manifest for approval and execute another.
    """

    def test_approval_is_void_when_payload_hash_changes(self):
        verify = getattr(workflow_runner, "approval_is_valid", None)
        if verify is None:
            self.fail(
                "C6 NOT IMPLEMENTED: workflow_runner.approval_is_valid(task_id, "
                "current_payload_sha256) is missing. An approval must be bound to the "
                "SHA-256 of what the human actually saw. See governance spec 6.2."
            )
        self.assertFalse(
            verify("manifest-gate", "0" * 64),
            "C6: an approval whose payload hash no longer matches must be void",
        )


class TestWorkClassNeverLowersAGate(unittest.TestCase):
    """An irreversible step carrying any work class (S, M, L, IRREVERSIBLE) keeps its gate."""

    HITL = os.path.join(REPO_ROOT, "skills", "agentic-system-architect", "scripts",
                        "hitl_gate_validator.py")

    def verdict(self, text):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp, True)
        path = os.path.join(tmp, "wf.md")
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        proc = subprocess.run([sys.executable, "-B", "-I", self.HITL, path, "--json"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return json.loads(proc.stdout.decode("utf-8")).get("result")

    def source(self):
        with open(os.path.join(WORKFLOWS_DIR, "design-ecosystem.md"), encoding="utf-8") as fh:
            return fh.read()

    def test_real_workflow_passes(self):
        self.assertEqual(self.verdict(self.source()), "PASS")

    def test_class_on_an_ungated_irreversible_step_fails_r1(self):
        for klass in ("S", "M", "L", "IRREVERSIBLE"):
            text = self.source().replace('"type": "gate"', '"type": "action"').replace(
                '"requires_approval": true', '"requires_approval": false').replace(
                '"id": "scaffold",', '"id": "scaffold",\n      "work_class": "%s",' % klass)
            self.assertEqual(self.verdict(text), "FAIL", klass)

    def test_class_in_the_description_does_not_lower_the_gate(self):
        text = self.source().replace('"type": "gate"', '"type": "action"').replace(
            '"requires_approval": true', '"requires_approval": false')
        self.assertEqual(self.verdict(text), "FAIL")

    def test_class_on_a_gated_step_still_passes(self):
        text = self.source().replace('"id": "scaffold",', '"id": "scaffold",\n      "work_class": "S",')
        self.assertEqual(self.verdict(text), "PASS")


if __name__ == "__main__":
    unittest.main(verbosity=2)
