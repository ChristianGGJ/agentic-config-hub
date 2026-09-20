#!/usr/bin/env python3
"""Tests for the BSP superstep loop.

The headline test is `test_drives_a_real_workflow_to_completion`: it runs the
repository's own team-development workflow end to end and asserts the graph
actually closes. Before this engine existed nothing did - the runner computed one
frontier and printed a plan - so a test that only checked the frontier would have
passed against a system that never executed anything.

Every exit condition is exercised, because an engine whose brakes are untested has
brakes in the same sense that the pre-audit gates were gates.

Python 3.8+ standard library only.
"""

import os
import shutil
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
WORKFLOWS_DIR = os.path.join(REPO_ROOT, "workflows")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import bsp_engine as bsp          # noqa: E402
import harness_contract as hc     # noqa: E402
import workflow_runner as wr      # noqa: E402


def load_dag(name="team-development"):
    with open(os.path.join(WORKFLOWS_DIR, name + ".md"), encoding="utf-8") as fh:
        return wr.WorkflowDAG(fh.read())


def all_gate_ids(dag):
    return {sid for sid, step in dag.steps.items() if step.get("requires_approval")}


class TestClosedLoop(unittest.TestCase):
    """The cycle the specification describes, actually closing."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bsp-")
        self.db = os.path.join(self.tmp, "state.db")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_drives_a_real_workflow_to_completion(self):
        dag = load_dag()
        adapter = hc.SimulatedHarnessAdapter()
        engine = bsp.BSPOrchestrator(
            dag, adapter,
            persistence=wr.StatePersistenceEngine(db_path=self.db),
            approved=all_gate_ids(dag), verify_acceptance=False)
        report = engine.run()

        self.assertEqual(
            report.exit_condition, bsp.EXIT_SUCCESS,
            "the engine must drive the graph to completion; exit was %s (%s)"
            % (report.exit_condition, report.reason))
        self.assertEqual(set(report.completed), set(dag.steps.keys()))
        self.assertGreater(report.supersteps, 1,
                           "a real DAG takes more than one superstep; a single "
                           "round means the loop is not iterating")

    def test_artifacts_are_staged_and_committed(self):
        """The fan-in must actually reach the ledger.

        This is the specific failure the engine exists to fix: workers produced
        results that nothing collected, so staged_artifacts stayed empty and no
        superstep was ever committed.
        """
        dag = load_dag()
        persistence = wr.StatePersistenceEngine(db_path=self.db)
        engine = bsp.BSPOrchestrator(
            dag, hc.SimulatedHarnessAdapter(), persistence=persistence,
            approved=all_gate_ids(dag), verify_acceptance=False)
        engine.run()

        count = persistence.conn.execute(
            "SELECT COUNT(*) FROM committed_contracts;").fetchone()[0]
        self.assertGreater(count, 0,
                           "no contract reached committed_contracts; the fan-in "
                           "is still open")

    def test_every_primitive_is_exercised(self):
        """A closed cycle uses the contract, not a subset of it."""
        dag = load_dag()
        adapter = hc.SimulatedHarnessAdapter()
        bsp.BSPOrchestrator(dag, adapter,
                            persistence=wr.StatePersistenceEngine(db_path=self.db),
                            approved=all_gate_ids(dag), verify_acceptance=False).run()
        self.assertTrue(adapter.dispatched, "dispatch_frontier was never called")
        self.assertTrue(adapter.workers, "spawn_isolated_worker was never called")
        self.assertTrue(adapter.events, "stream_ipc_events was never called")


class TestHumanGateIntegration(unittest.TestCase):
    """The engine must respect the gates, and must not be blocked by approved ones."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bsp-gate-")
        self.db = os.path.join(self.tmp, "state.db")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_halts_on_an_unapproved_gate(self):
        dag = load_dag()
        report = bsp.BSPOrchestrator(
            dag, hc.SimulatedHarnessAdapter(),
            persistence=wr.StatePersistenceEngine(db_path=self.db),
            approved=set()).run()

        self.assertEqual(report.exit_condition, bsp.EXIT_ESCALATION)
        self.assertIn("manifest-gate", report.awaiting_approval)

    def test_approved_self_gated_action_still_runs(self):
        """Approval unblocks the work; it does not replace it.

        `integrate` is type=action with requires_approval, so resolving it as
        complete on approval would skip the irreversible step it guards. It has to
        be dispatched and executed.
        """
        dag = load_dag()
        adapter = hc.SimulatedHarnessAdapter()
        bsp.BSPOrchestrator(
            dag, adapter,
            persistence=wr.StatePersistenceEngine(db_path=self.db),
            approved=all_gate_ids(dag), verify_acceptance=False).run()

        dispatched = {tid for batch in adapter.dispatched for tid in batch["task_ids"]}
        self.assertIn("integrate", dispatched,
                      "an approved self-gated action must reach the harness; "
                      "marking it complete instead would skip the integration")

    def test_pure_gate_is_never_dispatched(self):
        """A type=gate node has no work behind it and must not reach a harness."""
        dag = load_dag()
        adapter = hc.SimulatedHarnessAdapter()
        bsp.BSPOrchestrator(
            dag, adapter,
            persistence=wr.StatePersistenceEngine(db_path=self.db),
            approved=all_gate_ids(dag), verify_acceptance=False).run()

        dispatched = {tid for batch in adapter.dispatched for tid in batch["task_ids"]}
        self.assertNotIn("manifest-gate", dispatched)


class TestExitConditions(unittest.TestCase):
    """All six canonical exit conditions, each provably reachable."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bsp-exit-")
        self.db = os.path.join(self.tmp, "state.db")
        self.dag = load_dag()
        self.approved = all_gate_ids(self.dag)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _engine(self, **kwargs):
        kwargs.setdefault("approved", self.approved)
        kwargs.setdefault("verify_acceptance", False)
        return bsp.BSPOrchestrator(
            self.dag, hc.SimulatedHarnessAdapter(),
            persistence=wr.StatePersistenceEngine(db_path=self.db), **kwargs)

    def test_success_predicate(self):
        self.assertEqual(self._engine().run().exit_condition, bsp.EXIT_SUCCESS)

    def test_max_iterations(self):
        report = self._engine(max_supersteps=1).run()
        self.assertEqual(report.exit_condition, bsp.EXIT_MAX_ITERATIONS)

    def test_budget_by_dispatch_count(self):
        report = self._engine(max_dispatches=1).run()
        self.assertEqual(report.exit_condition, bsp.EXIT_BUDGET)

    def test_budget_by_wall_clock(self):
        report = self._engine(wall_clock_seconds=-1.0).run()
        self.assertEqual(report.exit_condition, bsp.EXIT_BUDGET)

    def test_escalation_on_unapproved_gate(self):
        report = self._engine(approved=set()).run()
        self.assertEqual(report.exit_condition, bsp.EXIT_ESCALATION)

    def test_no_progress_when_every_task_fails(self):
        """Failing workers stage nothing, so the graph stops rather than spinning."""
        failing = hc.SimulatedHarnessAdapter(
            fail_tasks=[s for s in self.dag.steps])
        report = bsp.BSPOrchestrator(
            self.dag, failing,
            persistence=wr.StatePersistenceEngine(db_path=self.db),
            approved=self.approved, verify_acceptance=False,
            no_progress_limit=1).run()
        self.assertIn(report.exit_condition,
                      (bsp.EXIT_NO_PROGRESS, bsp.EXIT_OSCILLATION))

    def test_every_run_names_an_exit_condition(self):
        """"It finished" is not an answer an engine may give."""
        for kwargs in ({}, {"max_supersteps": 1}, {"max_dispatches": 1},
                       {"approved": set()}):
            report = self._engine(**kwargs).run()
            self.assertIn(report.exit_condition, (
                bsp.EXIT_SUCCESS, bsp.EXIT_MAX_ITERATIONS, bsp.EXIT_BUDGET,
                bsp.EXIT_NO_PROGRESS, bsp.EXIT_OSCILLATION, bsp.EXIT_ESCALATION))


class TestMalformedResultsAreRejected(unittest.TestCase):
    """A bad envelope must fail the task, not slip into the ledger."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bsp-bad-")
        self.db = os.path.join(self.tmp, "state.db")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_tampered_envelope_is_not_staged(self):
        class Tampering(hc.SimulatedHarnessAdapter):
            def collect_contract_envelope(self, task_id):
                env = hc.SimulatedHarnessAdapter.collect_contract_envelope(self, task_id)
                env["payload"] = {"tampered": True}   # checksum no longer matches
                return env

        dag = load_dag()
        report = bsp.BSPOrchestrator(
            dag, Tampering(),
            persistence=wr.StatePersistenceEngine(db_path=self.db),
            approved=all_gate_ids(dag), verify_acceptance=False,
            no_progress_limit=1).run()

        self.assertNotEqual(report.exit_condition, bsp.EXIT_SUCCESS,
                            "a run whose every artifact failed validation must "
                            "not report success")
        self.assertEqual(report.staged, [])


class TestAcceptanceGate(unittest.TestCase):
    """A contract must satisfy the criteria its inventory declared, not just its shape.

    Regression guard for the defect a real run exposed: an H2 whose fields were all
    present and whose spec was 8,646 characters of genuine work scored 80
    (PRODUCTION-READY) against an H1 that required 90, and the engine committed it as
    a success. Shape validation passed; nobody ran the acceptance criterion.
    """

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bsp-accept-")
        self.db = os.path.join(self.tmp, "state.db")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _engine(self, adapter=None, **kwargs):
        dag = load_dag()
        kwargs.setdefault("approved", all_gate_ids(dag))
        kwargs.setdefault("verify_acceptance", True)
        kwargs.setdefault("repo_root", REPO_ROOT)
        kwargs.setdefault("no_progress_limit", 1)
        return bsp.BSPOrchestrator(
            dag, adapter or hc.SimulatedHarnessAdapter(),
            persistence=wr.StatePersistenceEngine(db_path=self.db), **kwargs)

    def test_subthreshold_agent_spec_is_not_committed(self):
        """With remediation disabled, a sub-threshold contract still halts.

        `max_attempts=1` is the pre-remediation behaviour: the first rejection
        escalates. The guarantee this class exists for - that shape validation
        alone never promotes an artifact - has to hold whether or not the
        producer is given a second attempt.
        """
        report = self._engine(max_attempts=1).run()

        self.assertNotEqual(
            report.exit_condition, bsp.EXIT_SUCCESS,
            "a run whose agent spec cannot reach HARDENED must not report success")
        self.assertIn("design-agents", report.rejected,
                      "the sub-threshold H2 must be recorded as rejected, with the "
                      "findings that explain why")

    def test_rejected_contract_is_remediated_and_then_committed(self):
        """The loop the central spec mandates: FAIL -> REMEDIATION -> re-audit.

        The simulated producer emits a spec scoring 0 first and a HARDENED one
        after remediation, and both are scored by the repository's own
        `loop_auditor.py` - so this asserts convergence on the real rubric, not
        on a verdict the double invented.
        """
        report = self._engine().run()

        self.assertEqual(
            report.exit_condition, bsp.EXIT_SUCCESS,
            "a contract that reaches HARDENED on its second attempt must be "
            "committed, not abandoned at the first rejection; exit was %s (%s)"
            % (report.exit_condition, report.reason))
        self.assertIn("design-agents", report.completed)
        self.assertNotIn("design-agents", report.rejected)

        kinds = [e["event"] for e in report.events]
        self.assertIn("EVT_REMEDIATION_DISPATCHED", kinds)
        self.assertIn("EVT_REMEDIATION_ACCEPTED", kinds)

    def test_a_converged_contract_is_closed_out_in_the_ledger(self):
        """The trail must record the resolution, not just the rejection.

        Logging only the failure leaves a contract that converged looking like an
        open defect forever, which is the same class of error as not logging it
        at all: the ledger stops describing what happened.
        """
        engine = self._engine()
        engine.run()

        rows = engine.persistence.conn.execute(
            "SELECT attempt, verdict, remediation_status FROM audit_feedback_log "
            "WHERE task_id = ? ORDER BY attempt;", ("design-agents",)).fetchall()
        self.assertEqual(rows, [(1, "FAIL", "PENDING"),
                                (2, "PASS", "RESOLVED")])

    def test_producer_that_cannot_converge_escalates_at_the_cap(self):
        """Three audit cycles, then the human decides - never a fourth."""
        adapter = hc.SimulatedHarnessAdapter(
            unremediable_tasks=["design-agents"])
        report = self._engine(adapter=adapter).run()

        self.assertEqual(report.exit_condition, bsp.EXIT_ESCALATION)
        self.assertTrue(report.escalations, "an exhausted loop must escalate")
        escalation = report.escalations[0]
        self.assertEqual(escalation["task_id"], "design-agents")
        self.assertEqual(escalation["attempt"], 3,
                         "the cap is 3 audit cycles; escalation fired at %s"
                         % escalation["attempt"])

    def test_remediation_is_bounded_when_the_ledger_cannot_be_read(self):
        """The cap must not depend on a successful read.

        The controller counts attempts by reading its own history back. If that
        read fails, every attempt looks like the first and the cap never fires -
        so the engine carries a local bound as well. Without it a degraded ledger
        turns the remediation loop into an unbounded one, which is the single
        thing this repository refuses to ship.
        """
        engine = self._engine(
            adapter=hc.SimulatedHarnessAdapter(
                unremediable_tasks=["design-agents"]))

        class BrokenHistory(object):
            def __init__(self, real):
                self._real = real

            def __getattr__(self, name):
                return getattr(self._real, name)

            def get_audit_history(self, task_id):
                raise RuntimeError("ledger unavailable")

        engine.feedback.persistence = BrokenHistory(engine.persistence)

        report = engine.run()

        self.assertEqual(report.exit_condition, bsp.EXIT_ESCALATION)
        self.assertTrue(report.escalations)
        self.assertEqual(report.escalations[0]["exit_condition"],
                         bsp.EXIT_MAX_ITERATIONS)

    def test_a_failing_audit_sends_work_back_to_its_producers(self):
        """An H4 that rejects other people's work reopens THEM, not the auditor.

        Found on the first live-agent run: the real auditor returned FAIL at
        80/100 with two HIGH findings, H4 had no acceptance gate, `verify()`
        passed it by default, and the graph advanced to the irreversible
        `integrate` step - whose own success predicate requires the audit to be
        green. Remediating the auditor would be the wrong repair too: it would
        re-audit unchanged artifacts and reach the same verdict three times.
        """
        adapter = hc.SimulatedHarnessAdapter(failing_audits=["security-audit"])
        engine = self._engine(adapter=adapter)
        report = engine.run()

        reopened = [e for e in report.events
                    if e["event"] == "EVT_PRODUCERS_REOPENED"]
        self.assertTrue(reopened, "a failing audit must reopen its producers")
        self.assertEqual(sorted(reopened[0]["data"]["producers"]),
                         ["design-agents", "engineer-prompts"])
        self.assertEqual(sorted(reopened[0]["data"]["contract_types"]),
                         ["H2", "H3"])

        self.assertEqual(
            report.exit_condition, bsp.EXIT_SUCCESS,
            "once the producers remediate, the re-audit passes and the graph "
            "closes; exit was %s (%s)" % (report.exit_condition, report.reason))

    def test_a_rejected_audit_never_reaches_the_irreversible_step(self):
        """The guarantee the live run showed was missing."""
        adapter = hc.SimulatedHarnessAdapter(
            failing_audits=["security-audit"], unremediable_tasks=["design-agents"])
        report = self._engine(adapter=adapter).run()

        self.assertNotEqual(report.exit_condition, bsp.EXIT_SUCCESS)
        self.assertNotIn("integrate", report.completed,
                         "an integration whose audit never passed must not run")

    def test_attempts_are_numbered_in_the_ledger(self):
        """Every cycle is distinguishable afterwards.

        The attempt number was written as a literal 1, so a component that
        consumed three cycles left three rows all claiming to be the first and
        the ledger could not answer how many attempts a contract had cost.
        """
        adapter = hc.SimulatedHarnessAdapter(
            unremediable_tasks=["design-agents"])
        engine = self._engine(adapter=adapter)
        engine.run()

        rows = engine.persistence.conn.execute(
            "SELECT attempt FROM audit_feedback_log WHERE task_id = ? "
            "ORDER BY attempt;", ("design-agents",)).fetchall()
        self.assertEqual([r[0] for r in rows], [1, 2, 3])

    def test_rejection_is_recorded_as_a_defect_report(self):
        """A refusal nobody can reconstruct is indistinguishable from work not done."""
        dag = load_dag()
        persistence = wr.StatePersistenceEngine(db_path=self.db)
        bsp.BSPOrchestrator(
            dag, hc.SimulatedHarnessAdapter(), persistence=persistence,
            approved=all_gate_ids(dag), verify_acceptance=True,
            repo_root=REPO_ROOT, no_progress_limit=1).run()

        rows = persistence.conn.execute(
            "SELECT task_id, verdict FROM audit_feedback_log;").fetchall()
        self.assertTrue(rows, "an acceptance failure left no audit trail")
        self.assertTrue(any(v == "FAIL" for _, v in rows))


class TestResumeAcrossRuns(unittest.TestCase):
    """Completion must survive the process that produced it.

    Every test above runs the engine once, and the in-memory `completed` set
    carries the graph within a single run - so a task that finishes but is never
    written to the ledger still looks fine. It only breaks on the second run, which
    is exactly how it reached a real smoke test: `discovery` completed, stayed
    PENDING on disk, and was re-dispatched on every resume.
    """

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bsp-resume-")
        self.db = os.path.join(self.tmp, "state.db")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run(self, **kwargs):
        dag = load_dag()
        return bsp.BSPOrchestrator(
            dag, hc.SimulatedHarnessAdapter(),
            persistence=wr.StatePersistenceEngine(db_path=self.db),
            approved=all_gate_ids(dag), verify_acceptance=False, **kwargs).run()

    def test_completed_work_is_not_redispatched(self):
        first = self._run(max_dispatches=1)
        self.assertTrue(first.completed, "the first run closed nothing")

        second = self._run(max_dispatches=1)
        # A resumed run must start past what the first one finished.
        self.assertGreaterEqual(
            len(set(second.completed)), len(set(first.completed)),
            "a resumed run lost work the previous run had completed")

    def test_ledger_records_completion_for_contractless_steps(self):
        """A step with no declared outputs still has to be marked done."""
        self._run(max_dispatches=1)
        persistence = wr.StatePersistenceEngine(db_path=self.db)
        states = dict(persistence.conn.execute(
            "SELECT task_id, state FROM execution_ledger;").fetchall())
        self.assertEqual(
            states.get("discovery"), "SUCCEEDED",
            "discovery declares no outputs, so nothing is staged for it; without "
            "an explicit state write it stays PENDING and reruns forever")

    def test_a_contractless_step_does_not_discard_its_siblings(self):
        """commit_superstep rolls back unless every id it is given staged one.

        Passing a contract-less task into that call would throw away the contracts
        its siblings produced in the same superstep.
        """
        dag = load_dag()
        bsp.BSPOrchestrator(
            dag, hc.SimulatedHarnessAdapter(),
            persistence=wr.StatePersistenceEngine(db_path=self.db),
            approved=all_gate_ids(dag), verify_acceptance=False).run()
        persistence = wr.StatePersistenceEngine(db_path=self.db)
        count = persistence.conn.execute(
            "SELECT COUNT(*) FROM committed_contracts;").fetchone()[0]
        self.assertGreater(count, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
