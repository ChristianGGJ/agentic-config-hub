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
import contract_verifier          # noqa: E402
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

    def test_a_reopened_task_is_not_reported_as_failed(self):
        """Found by adversarial review.

        Reopening sends work back; it is not a terminal failure. Treating it as
        one put `security-audit` in `completed` AND in `failed` AND in
        `rejected` on a run that exited success_predicate. The H5 handoff is
        built from this report and its acceptance criterion is an empty
        deviations list, so a self-contradicting report is not cosmetic.
        """
        adapter = hc.SimulatedHarnessAdapter(failing_audits=["security-audit"])
        report = self._engine(adapter=adapter).run()
        summary = report.as_dict()

        self.assertEqual(summary["exit_condition"], bsp.EXIT_SUCCESS)
        self.assertEqual(
            sorted(set(summary["completed"]) & set(summary["failed"])), [],
            "no task may be reported as completed and failed at once")
        self.assertEqual(summary["failed"], [])
        self.assertEqual(summary["rejected"], {})

    def test_a_reopened_task_is_left_pending_not_failed_in_the_ledger(self):
        """Pending re-execution is exactly what PENDING means."""
        adapter = hc.SimulatedHarnessAdapter(failing_audits=["security-audit"])
        engine = self._engine(adapter=adapter)
        engine.run()
        state = engine.persistence.conn.execute(
            "SELECT state FROM execution_ledger WHERE task_id = ?;",
            ("security-audit",)).fetchone()
        self.assertEqual(state[0], "SUCCEEDED",
                         "the re-audit passed, so the ledger must say so")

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


class TestContractShapeAgreement(unittest.TestCase):
    """Staging and the acceptance gate must read a payload the same way.

    They did not, twice, in opposite directions. First the acceptance gate read
    `baseline_scores` only as {agent: {metric: value}}, so a flat payload
    measured nothing and H3 could never pass. That gate was taught both shapes
    and staging was not - so on the next live run an agent returned the nested
    form with every score between 0.88 and 0.93, against a floor of 0.85, and
    staging rejected it with "below the 0.85 acceptance threshold". The message
    was false: the flat lookup found no key and read 0.0.

    These assert agreement rather than either behaviour on its own, because it
    is disagreement that rejects correct work.
    """

    NESTED = {"cs-pr-reviewer": {"relevance": 0.90, "faithfulness": 0.93},
              "cs-review-consolidator": {"relevance": 0.88, "faithfulness": 0.91}}
    FLAT = {"relevance": 0.90, "faithfulness": 0.93}

    def _payload(self, scores):
        return {"agent_name": "cs-prompt-engineer",
                "system_prompt": "You review diffs.",
                "eval_set": [{"input": "case-1", "expected": "ok"}],
                "baseline_scores": scores}

    def _both(self, scores):
        payload = self._payload(scores)
        staged = wr.ContractValidator.validate("H3", payload)[0]
        accepted = contract_verifier.verify("H3", payload,
                                            repo_root=REPO_ROOT).passed
        return staged, accepted

    def test_nested_scores_above_the_floor_are_accepted_by_both(self):
        self.assertEqual(self._both(self.NESTED), (True, True))

    def test_flat_scores_above_the_floor_are_accepted_by_both(self):
        self.assertEqual(self._both(self.FLAT), (True, True))

    WRAPPED = {"by_component": {"cs-pr-reviewer": {"relevance": 0.892,
                                                   "faithfulness": 1.0},
                                "cs-review-consolidator": {"relevance": 0.95,
                                                           "faithfulness": 1.0}},
               "overall": {"avg_groundedness": 0.682, "coverage": 1.0},
               "non_blocking_note": "groundedness is below target but is not "
                                    "part of the acceptance bar"}

    def test_metrics_are_found_whatever_depth_they_sit_at(self):
        """A live producer wrapped correct scores and had them rejected.

        It returned {"by_component": {agent: {...}}, "overall": {...}, note} -
        both agents above the floor, with the extra metrics kept out of the way.
        A fixed-depth reader took "by_component" and "overall" for the agents,
        found no metrics in either, and rejected sound work. Third shape of this
        one field, third rejection of work that was right.
        """
        self.assertEqual(self._both(self.WRAPPED), (True, True))
        groups = dict(contract_verifier.baseline_score_groups(self.WRAPPED))
        self.assertIn("cs-pr-reviewer", groups)
        self.assertIn("cs-review-consolidator", groups)

    def test_a_low_score_is_still_caught_when_wrapped(self):
        """Tolerating the shape must not stop reading the numbers."""
        wrapped = {"by_component": {"cs-x": {"relevance": 0.40,
                                             "faithfulness": 0.99}}}
        self.assertEqual(self._both(wrapped), (False, False))

    def test_a_score_below_the_floor_is_rejected_by_both(self):
        self.assertEqual(
            self._both({"a": {"relevance": 0.40, "faithfulness": 0.95}}),
            (False, False))

    def test_staging_and_acceptance_agree_on_every_h4_verdict(self):
        """Neither reader may reject a verdict the other accepts.

        This has now gone wrong five times in this codebase, each time the same
        way: two places read one contract field, one was updated, the other was
        not. Most recently PASS_WITH_RISKS was added to the acceptance gate; the
        auditor used it, the gate approved, and staging rejected it a step
        earlier for not being one of two hardcoded values. The run reported
        FAILED with no audit record at all.

        Asserting agreement is the guard; a matching edit is not.
        """
        for verdict in sorted(contract_verifier.VALID_H4_VERDICTS):
            payload = {"target_component": "pkg", "verdict": verdict,
                       "score": 95, "findings": [], "remediation_hints": []}
            staged = wr.ContractValidator.validate("H4", payload)
            self.assertTrue(
                staged[0],
                "staging rejects %s, which the acceptance gate knows: %s"
                % (verdict, staged[1]))

    def test_an_unknown_verdict_is_rejected_by_staging_too(self):
        ok, errors = wr.ContractValidator.validate("H4", {
            "target_component": "pkg", "verdict": "LGTM", "score": 95,
            "findings": [], "remediation_hints": []})
        self.assertFalse(ok)
        self.assertTrue(any("verdict" in e for e in errors), errors)

    def test_the_rejection_names_the_metric_it_measured(self):
        """"Below the threshold" without a number is how a false rejection hides."""
        _ok, errors = wr.ContractValidator.validate(
            "H3", self._payload({"a": {"relevance": 0.40, "faithfulness": 0.95}}))
        self.assertTrue(any("0.4" in e for e in errors), errors)


class TestMultiComponentPackages(unittest.TestCase):
    """One task can own several agents; each is judged on its own.

    The inventory assigned two agents to `design-agents`, and the envelope is
    one per task because `staged_artifacts` keys on task_id. So the components
    travel inside the payload - and the point of enumerating them is that the
    package used to be audited as one concatenated document. The live auditor
    said it plainly: "loop_auditor.py scores both agent specs at 80/100". One
    number for two artifacts lets a sound spec carry an unsafe one.
    """

    HARDENED = hc.HARDENED_SPEC_MARKDOWN % "cs-good"
    WEAK = "# cs-weak\n\nA specification that declares no controls at all.\n"
    EXITS = {"max_iterations": "3 cycles", "no_progress": "2 cycles",
             "oscillation": "hash repeat", "budget": "20 calls",
             "success_predicate": "score >= 90", "escalation_trigger": "red line"}

    def _component(self, name, spec):
        return {"agent_name": name, "spec_markdown": spec,
                "tool_schema": {"name": "noop", "input_schema": {"type": "object"}},
                "exit_conditions": dict(self.EXITS)}

    def _verify(self, payload):
        return contract_verifier.verify("H2", payload, repo_root=REPO_ROOT)

    def test_every_component_is_scored_separately(self):
        result = self._verify({"components": [
            self._component("cs-good", self.HARDENED),
            self._component("cs-also-good", self.HARDENED)]})
        self.assertTrue(result.passed, result.findings)
        self.assertIn("cs-good.score", result.measurements)
        self.assertIn("cs-also-good.score", result.measurements)
        self.assertEqual(result.measurements["components_audited"], 2)

    def test_one_sound_component_cannot_carry_an_unsafe_one(self):
        result = self._verify({"components": [
            self._component("cs-good", self.HARDENED),
            self._component("cs-weak", self.WEAK)]})
        self.assertFalse(
            result.passed,
            "a package is only as good as its weakest agent; averaging is how "
            "an unsafe spec ships behind a hardened one")
        self.assertTrue(any("cs-weak" in f for f in result.findings),
                        result.findings)
        self.assertTrue(all("cs-good' scored" not in f for f in result.findings),
                        "the sound component must not be blamed")

    def test_the_package_score_is_its_weakest_component(self):
        result = self._verify({"components": [
            self._component("cs-good", self.HARDENED),
            self._component("cs-weak", self.WEAK)]})
        self.assertEqual(result.measurements["score"],
                         result.measurements["cs-weak.score"])

    def test_a_single_component_payload_still_works(self):
        """Artifacts produced before this shape existed stay valid."""
        result = self._verify({"agent_name": "cs-good",
                               "spec_markdown": self.HARDENED})
        self.assertTrue(result.passed, result.findings)

    def test_staging_checks_exit_conditions_on_every_component(self):
        payload = {"components": [
            self._component("cs-good", self.HARDENED),
            self._component("cs-incomplete", self.HARDENED)]}
        del payload["components"][1]["exit_conditions"]["oscillation"]
        ok, errors = wr.ContractValidator.validate("H2", payload)
        self.assertFalse(ok)
        self.assertTrue(any("cs-incomplete" in e for e in errors), errors)

    def test_staging_accepts_a_well_formed_package(self):
        ok, errors = wr.ContractValidator.validate("H2", {"components": [
            self._component("cs-good", self.HARDENED),
            self._component("cs-two", self.HARDENED)]})
        self.assertTrue(ok, errors)


class TestInputContractsReachTheirConsumer(unittest.TestCase):
    """A step's real input is often another step's contract.

    Those live in the ledger, not on disk, and `_resolve_inputs` only ever
    inlined repository files. So the security auditor ran with H2 and H3 both
    committed, was told "Required inputs: []", went looking in the working tree,
    found the repository's own agents and escalated rather than audit artifacts
    that were not the ones under review. It was right to; the plumbing failed.
    """

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bsp-inputs-")
        self.db = os.path.join(self.tmp, "state.db")
        self.persistence = wr.StatePersistenceEngine(db_path=self.db)
        self.dag = load_dag()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _engine(self):
        return bsp.BSPOrchestrator(self.dag, hc.SimulatedHarnessAdapter(),
                                   persistence=self.persistence)

    #: Exit conditions every H2 payload must carry to clear staging.
    EXITS = {"max_iterations": "3", "no_progress": "2", "oscillation": "hash",
             "budget": "20 calls", "success_predicate": ">= 90",
             "escalation_trigger": "red line"}

    def _commit(self, task_id, contract_type, payload, superstep=1):
        self.persistence.register_tasks(self.dag.name, superstep, [{"id": task_id}])
        ok, errors = self.persistence.stage_artifact(
            task_id, superstep, contract_type, payload)
        # Assert rather than ignore: a fixture rejected by staging would make
        # these tests pass or fail for a reason that has nothing to do with them.
        assert ok, "fixture rejected by staging: %s" % errors
        self.persistence.commit_superstep(superstep, [task_id])

    def test_a_declared_contract_input_is_attached(self):
        self._commit("design-agents", "H2",
                     {"agent_name": "cs-x", "spec_markdown": "# cs-x",
                      "tool_schema": {"name": "noop"},
                      "exit_conditions": dict(self.EXITS)})
        step = {"id": "security-audit",
                "inputs": ["H2_Agent_Spec_Package"]}
        enriched = self._engine()._attach_input_contracts(bsp.RunReport(), step)
        attached = enriched.get("_input_contracts") or []
        self.assertEqual(len(attached), 1)
        self.assertEqual(attached[0]["contract_type"], "H2")
        self.assertEqual(attached[0]["producer_task"], "design-agents")

    def test_only_the_declared_types_are_attached(self):
        self._commit("design-agents", "H2",
                     {"agent_name": "a", "spec_markdown": "x",
                      "tool_schema": {"name": "noop"},
                      "exit_conditions": dict(self.EXITS)})
        self._commit("engineer-prompts", "H3",
                     {"agent_name": "b", "system_prompt": "y",
                      "eval_set": [{"input": "i", "expected": "o"}],
                      "baseline_scores": {"relevance": 0.9,
                                          "faithfulness": 0.93}},
                     superstep=2)
        step = {"id": "security-audit", "inputs": ["H3_Prompt_Package"]}
        attached = self._engine()._attach_input_contracts(
            bsp.RunReport(), step).get("_input_contracts") or []
        self.assertEqual([c["contract_type"] for c in attached], ["H3"])

    def test_a_file_input_is_left_to_the_adapter(self):
        """Contract inputs and file inputs coexist; neither shadows the other."""
        step = {"id": "discovery", "inputs": ["context/some-brief.md"]}
        enriched = self._engine()._attach_input_contracts(bsp.RunReport(), step)
        self.assertNotIn("_input_contracts", enriched)

    def test_a_consumer_with_nothing_to_consume_is_reported(self):
        """Dispatching it silently is how the auditor got a task it could not do."""
        report = bsp.RunReport()
        step = {"id": "security-audit", "inputs": ["H2_Agent_Spec_Package"]}
        self._engine()._attach_input_contracts(report, step)
        self.assertIn("EVT_INPUT_CONTRACTS_MISSING",
                      [e["event"] for e in report.events])

    def test_a_consumer_missing_a_declared_input_is_not_dispatched(self):
        """A warning that stops nothing is not a control.

        The engine emitted EVT_INPUT_CONTRACTS_MISSING under a comment reading
        "say it rather than dispatch silently" - and then dispatched silently.
        The H5 author found it from the other side: handed no H1, it had no
        component list, no per-component criteria and no budget shares, and
        reported the entire handoff as uncertifiable.
        """
        report = bsp.RunReport()
        step = {"id": "team-retro-check",
                "inputs": ["H1_Component_Inventory", "H4_Audit_Verdict"]}
        enriched = self._engine()._attach_input_contracts(report, step)

        self.assertFalse(
            self._engine()._check_input_consistency(report, enriched, set()),
            "a step whose declared inputs were never produced must not run")
        self.assertIn("team-retro-check", report.rejected)
        self.assertTrue(any("H1" in f for f in report.rejected["team-retro-check"]),
                        report.rejected)

    def test_a_consumer_with_all_its_inputs_is_dispatched(self):
        """The guard must not block a step whose inputs are actually there."""
        self._commit("design-agents", "H2",
                     {"agent_name": "cs-x", "spec_markdown": "# cs-x",
                      "tool_schema": {"name": "noop"},
                      "exit_conditions": dict(self.EXITS)})
        report = bsp.RunReport()
        step = {"id": "security-audit", "inputs": ["H2_Agent_Spec_Package"]}
        enriched = self._engine()._attach_input_contracts(report, step)
        self.assertTrue(
            self._engine()._check_input_consistency(report, enriched, set()))


class TestFindingsRouteBackToProducers(unittest.TestCase):
    """A finding must reach whoever produced the artifact it is against.

    The prompt asks each finding to name the component; the extractor matched
    only `H[1-5]`. A live auditor wrote `"component": "cs-pr-reviewer"`, exactly
    as asked, nothing matched, and the loop remediated the auditor instead of
    reopening the producers. The prompt asked for one thing and the parser
    wanted another.
    """

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bsp-route-")
        self.persistence = wr.StatePersistenceEngine(
            db_path=os.path.join(self.tmp, "state.db"))
        self.dag = load_dag()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _engine(self):
        return bsp.BSPOrchestrator(self.dag, hc.SimulatedHarnessAdapter(),
                                   persistence=self.persistence)

    def test_a_contract_type_is_extracted(self):
        targets = contract_verifier.remediation_targets(
            {"findings": [{"component": "H2 - cs-pr-reviewer.md"}]})
        self.assertEqual(targets, ["H2"])

    def test_a_bare_component_name_is_extracted(self):
        """The form a real auditor wrote."""
        targets = contract_verifier.remediation_targets({"findings": [
            {"component": "cs-pr-reviewer"},
            {"component": "cs-review-consolidator"}]})
        self.assertEqual(targets, ["cs-pr-reviewer", "cs-review-consolidator"])

    def test_a_contract_type_resolves_to_its_producing_step(self):
        self.assertEqual(self._engine()._producers_of(["H2"]), ["design-agents"])

    def test_a_component_name_resolves_through_the_ledger(self):
        self.persistence.register_tasks(self.dag.name, 1, [{"id": "design-agents"}])
        self.persistence.stage_artifact(
            "design-agents", 1, "H2",
            {"agent_name": "cs-pr-reviewer", "spec_markdown": "# cs-pr-reviewer",
             "tool_schema": {"name": "noop"},
             "exit_conditions": {k: "v" for k in
                                 ("max_iterations", "no_progress", "oscillation",
                                  "budget", "success_predicate",
                                  "escalation_trigger")}})
        self.persistence.commit_superstep(1, ["design-agents"])
        self.assertEqual(self._engine()._producers_of(["cs-pr-reviewer"]),
                         ["design-agents"])

    def test_audit_history_is_chronological_so_the_cap_can_find_its_boundary(self):
        """Ordering by `attempt` silently disabled the attempt cap.

        Attempt numbers restart at 1 after an escalation, so a history of
        1,2,3,1,1 sorted by attempt reads 1,1,1,2,3 - and the most recent
        escalation lands at the END. The cycle boundary is found by scanning
        back for that escalation, so it found nothing, every attempt was
        numbered 1, the cap never fired, and a live run looped until the
        dispatch budget stopped it.
        """
        persistence = wr.StatePersistenceEngine(
            db_path=os.path.join(self.tmp, "history.db"))
        persistence.register_tasks(self.dag.name, 1, [{"id": "t"}])
        for attempt, status in ((1, "PENDING"), (2, "ESCALATED"),
                                (1, "PENDING"), (1, "PENDING")):
            persistence.log_audit_feedback("t", attempt, "FAIL", 50, {},
                                           "hash-%d" % attempt, status)

        history = persistence.get_audit_history("t")
        self.assertEqual([h["status"] for h in history],
                         ["PENDING", "ESCALATED", "PENDING", "PENDING"],
                         "history must read in insertion order")

        import audit_feedback
        cycle = audit_feedback.AuditFeedbackController.cycle_history(history)
        self.assertEqual(len(cycle), 2,
                         "only the attempts after the last escalation belong to "
                         "the current cycle")

    def test_a_non_numeric_score_is_a_finding_not_a_silent_zero(self):
        """A live auditor put an explanatory object in `score`.

        Every reader then defaulted it to 0, so the ledger recorded a zero the
        auditor never gave.
        """
        result = contract_verifier.verify(
            "H4", {"verdict": "PASS", "score": {"note": "engine-computed"},
                   "findings": [], "remediation_hints": []},
            repo_root=REPO_ROOT)
        self.assertFalse(result.passed)
        self.assertTrue(any("not a number" in f for f in result.findings),
                        result.findings)


class TestAcceptancePolicyCanBeSatisfied(unittest.TestCase):
    """The gate must reject bad work, not all work.

    Measured over six live audits of the same package: every one returned FAIL,
    none ever returned PASS, and the scores did not converge (58 -> 38 -> 52).
    The criterion was "verdict PASS and zero CRITICAL/HIGH" while the auditor was
    asked to hunt for untrusted input reaching a reasoning step - in an agent
    whose entire job is reading pull-request diffs that their author controls.
    It was asked to find a property the task guarantees, and its work was
    rejected for finding it. No design could have passed.

    So: a CRITICAL blocks; anything less is a risk carried to the human gate.
    """

    def _verify(self, verdict, severities, score=58):
        return contract_verifier.verify("H4", {
            "target_component": "pkg", "verdict": verdict, "score": score,
            "findings": [{"component": "cs-x", "severity": s,
                          "description": "untrusted input reaches a reasoning step"}
                         for s in severities],
            "remediation_hints": []}, repo_root=REPO_ROOT)

    def test_high_findings_alone_no_longer_block(self):
        """The exact shape of rounds 1 to 4, which blocked six times."""
        result = self._verify("PASS_WITH_RISKS", ["HIGH", "HIGH", "HIGH"])
        self.assertTrue(result.passed, result.findings)
        self.assertEqual(result.measurements["accepted_risks"], 3)

    def test_a_critical_still_blocks(self):
        result = self._verify("PASS_WITH_RISKS", ["CRITICAL", "HIGH"])
        self.assertFalse(result.passed)
        self.assertTrue(any("CRITICAL" in f for f in result.findings))

    def test_an_explicit_fail_is_respected(self):
        """Policy loosens the threshold; it does not overrule the auditor."""
        self.assertFalse(self._verify("FAIL", ["HIGH"]).passed)

    def test_a_clean_pass_passes(self):
        self.assertTrue(self._verify("PASS", [], score=95).passed)

    def test_an_unqualified_pass_is_held_to_the_score_floor(self):
        """PASS with a low score is incoherent; PASS_WITH_RISKS is the honest form."""
        self.assertFalse(self._verify("PASS", [], score=58).passed)
        self.assertTrue(self._verify("PASS_WITH_RISKS", [], score=58).passed)

    def test_an_unknown_verdict_blocks(self):
        self.assertFalse(self._verify("APPROVED", []).passed)

    def test_risks_are_surfaced_for_the_human_gate(self):
        """Accepted risk is only accepted if somebody saw it."""
        result = self._verify("PASS_WITH_RISKS", ["HIGH", "MEDIUM"])
        details = result.measurements["risk_details"]
        self.assertEqual([d["severity"] for d in details], ["HIGH", "MEDIUM"])
        self.assertTrue(all(d["component"] for d in details))


class TestDefectSeverityReachesTheProducer(unittest.TestCase):
    """Severity is what tells a producer which defect to fix first."""

    def _report(self, severities):
        import audit_feedback
        payload = {"verdict": "PASS_WITH_RISKS", "score": 40, "findings": [
            {"component": "cs-%d" % i, "severity": s,
             "description": "defect number %d in this package" % i}
            for i, s in enumerate(severities)], "remediation_hints": []}
        result = contract_verifier.verify("H4", payload, repo_root=REPO_ROOT)
        return audit_feedback.build_defect_report(
            "security-audit", "FAIL", 40, result.findings, result.measurements)

    def test_critical_severity_is_not_flattened_to_major(self):
        """Every entry used to be stamped MAJOR, whatever the auditor graded it."""
        defects = self._report(["CRITICAL", "CRITICAL"])["defects"]
        self.assertEqual([d["severity"] for d in defects],
                         ["CRITICAL", "CRITICAL"])

    def test_each_defect_appears_once(self):
        """The rendered sentence and the structured detail are the same defect."""
        defects = self._report(["CRITICAL", "CRITICAL"])["defects"]
        self.assertEqual(len(defects), 2)

    def test_the_defect_names_its_component(self):
        defects = self._report(["CRITICAL"])["defects"]
        self.assertTrue(defects[0]["component"])


class TestPromptSaysOnlyWhatIsTrue(unittest.TestCase):
    """Two lines in every prompt were false for most steps that received them."""

    def _prompt(self, task):
        import claude_code_adapter as cca
        return cca.ClaudeCodeHarnessAdapter(repo_root=REPO_ROOT)._build_prompt(task)

    def test_an_empty_input_list_is_not_announced(self):
        """"Required inputs: []" told an auditor its task had no artifacts."""
        self.assertNotIn("Required inputs",
                         self._prompt({"id": "x", "inputs": []}))

    def test_a_declared_input_list_is_announced(self):
        self.assertIn("Required inputs",
                      self._prompt({"id": "x", "inputs": ["H2_Agent_Spec_Package"]}))

    def test_only_a_gated_step_is_told_to_wait(self):
        """An auditor on an ungated step replied "I'll wait for your go-ahead"."""
        self.assertNotIn("wait", self._prompt({"id": "x"}).lower())
        self.assertIn("wait", self._prompt(
            {"id": "x", "requires_approval": True}).lower())

    def test_an_approved_gated_step_is_not_told_to_wait(self):
        """Approval unblocks the work; it must not re-block it in the prompt."""
        self.assertNotIn("wait", self._prompt(
            {"id": "x", "requires_approval": True, "_approved": True}).lower())

    def test_attached_contracts_are_inlined_and_scoped(self):
        prompt = self._prompt({"id": "security-audit",
                               "inputs": ["H2_Agent_Spec_Package"],
                               "_input_contracts": [
                                   {"contract_type": "H2",
                                    "producer_task": "design-agents",
                                    "payload": {"agent_name": "cs-x"}}]})
        self.assertIn("<input_contracts>", prompt)
        self.assertIn("cs-x", prompt)
        self.assertIn("ONLY artifacts in scope", prompt)


class TestRejectionsMustNameTheRealDefect(unittest.TestCase):
    """A rejection that misnames the defect cannot be remediated.

    An inventory declared each acceptance criterion as a runnable command, in a
    list. The verifier demanded a string and reported "declares no
    acceptance_criteria", which was false. The producer retried three times
    against a description of a problem it did not have, scoring 0, 0, 0, until
    no_progress stopped it.

    Prose is now rejected on purpose, because nothing can run it: the full live
    run's fourteen prose criteria were approved and never executed. The lesson
    above still holds for the rejection itself. It must say that the criterion is
    prose, which one it is, and what would be accepted instead.
    """

    TYPED = [{"id": "AC1", "check": "loop_auditor_min_score",
              "target": "agents/cs-a.md", "min_score": 90},
             {"id": "AC2", "check": "file_exists",
              "target": "agents/tools/cs-a.tools.json"}]

    def _inventory(self, criteria):
        return {"components": [{"id": "C1", "type": "agent", "purpose": "review",
                                "assigned_role": "cs-agent-designer",
                                "acceptance_criteria": criteria}],
                "budget_total": 20, "budget_unit": "dispatches"}

    def _verify(self, criteria):
        return contract_verifier.verify("H1", self._inventory(criteria),
                                        repo_root=REPO_ROOT)

    def test_a_list_of_typed_criteria_is_accepted(self):
        result = self._verify(self.TYPED)
        self.assertTrue(result.passed, result.findings)
        self.assertEqual(result.measurements["criteria"], 2)

    def test_prose_is_rejected_and_the_rejection_says_so(self):
        """Named as prose, with its position and the checks that would do."""
        findings = self._verify(
            ["loop_auditor.py path --min-score 90 exits 0"]).findings
        self.assertTrue(any("criterion #1 is prose" in f and "file_exists" in f
                            for f in findings), findings)
        findings = self._verify("loop_auditor score >= 90").findings
        self.assertTrue(any("as prose" in f for f in findings), findings)

    def test_an_empty_list_is_rejected(self):
        self.assertFalse(self._verify([]).passed)

    def test_the_rejection_says_what_it_actually_found(self):
        """"Declares none" and "declares an empty list" are different repairs."""
        findings = self._verify([]).findings
        self.assertTrue(any("empty list" in f for f in findings), findings)
        findings = self._verify(None).findings
        self.assertTrue(any("nothing" in f for f in findings), findings)


class TestContractsAgreeAboutTheSameAgent(unittest.TestCase):
    """Two contracts describing one agent must not contradict each other.

    `design-agents` and `engineer-prompts` both describe the same agents - one as
    a specification, the other as the prompt that deploys it - and nothing
    compared them. They diverged every round, and every divergence cost an audit
    to find: first the consolidator could read the diff in H2 and could not in
    H3; once that was fixed, H2 declared a budget of 8 tool calls and 5 minutes
    while H3's prompt said 5 calls and 90 seconds.

    It is decidable in code, so it is checked in code.
    """

    EXITS = {"max_iterations": "3 cycles", "no_progress": "2 cycles",
             "oscillation": "hash repeat", "budget": "8 tool calls, 5 minutes",
             "success_predicate": "all triaged", "escalation_trigger": "red line"}

    def _pair(self, h2_exits=None, h3_exits=None, h2_agents=("cs-a",),
              h3_agents=("cs-a",)):
        h2 = {"components": [{"agent_name": n, "spec_markdown": "# %s" % n,
                              "exit_conditions": dict(h2_exits or self.EXITS)}
                             for n in h2_agents]}
        h3 = {"agent_name": list(h3_agents),
              "system_prompt": {n: "prompt" for n in h3_agents},
              "exit_conditions": {n: dict(h3_exits or self.EXITS)
                                  for n in h3_agents}}
        return [{"contract_type": "H2", "producer_task": "design-agents",
                 "payload": h2},
                {"contract_type": "H3", "producer_task": "engineer-prompts",
                 "payload": h3}]

    def test_matching_contracts_pass(self):
        result = contract_verifier.verify_cross_contract(self._pair())
        self.assertTrue(result.passed, result.findings)

    def test_a_differing_exit_condition_is_caught(self):
        """The exact divergence a live audit spent money to discover."""
        drifted = dict(self.EXITS, budget="5 tool calls, 90s")
        result = contract_verifier.verify_cross_contract(
            self._pair(h3_exits=drifted))
        self.assertFalse(result.passed)
        self.assertTrue(any("budget" in f for f in result.findings),
                        result.findings)

    def test_a_spec_without_a_prompt_is_caught(self):
        result = contract_verifier.verify_cross_contract(
            self._pair(h2_agents=("cs-a", "cs-b"), h3_agents=("cs-a",)))
        self.assertFalse(result.passed)
        self.assertTrue(any("cs-b" in f and "no prompt" in f
                            for f in result.findings), result.findings)

    def test_a_prompt_without_a_spec_is_caught(self):
        result = contract_verifier.verify_cross_contract(
            self._pair(h2_agents=("cs-a",), h3_agents=("cs-a", "cs-ghost")))
        self.assertFalse(result.passed)
        self.assertTrue(any("cs-ghost" in f for f in result.findings),
                        result.findings)

    def test_one_contract_alone_is_not_judged(self):
        """Nothing to cross-check against is not a finding."""
        only_h2 = [c for c in self._pair() if c["contract_type"] == "H2"]
        self.assertTrue(contract_verifier.verify_cross_contract(only_h2).passed)

    def test_an_inconsistent_consumer_is_not_dispatched(self):
        """And the producers are reopened without paying an agent to notice."""
        tmp = tempfile.mkdtemp(prefix="bsp-cross-")
        self.addCleanup(shutil.rmtree, tmp, True)
        dag = load_dag()
        engine = bsp.BSPOrchestrator(
            dag, hc.SimulatedHarnessAdapter(),
            persistence=wr.StatePersistenceEngine(
                db_path=os.path.join(tmp, "state.db")))
        step = dict(dag.steps["security-audit"])
        # The auditor is also handed the approved inventory, as the workflow
        # declares. It takes no part in an H2/H3 disagreement.
        step["_input_contracts"] = self._pair(
            h3_exits=dict(self.EXITS, budget="5 tool calls, 90s")) + [
            {"contract_type": "H1", "producer_task": "component-inventory",
             "payload": {"components": [], "budget_total": 20}}]
        report = bsp.RunReport()
        completed = {"component-inventory", "design-agents", "engineer-prompts"}

        self.assertFalse(engine._check_input_consistency(report, step, completed))
        self.assertNotIn("design-agents", completed)
        self.assertNotIn("engineer-prompts", completed)
        self.assertIn("component-inventory", completed,
                      "an H2/H3 mismatch must not send the approved inventory "
                      "back: that voids its approval over nothing it did")
        self.assertIn("EVT_INPUT_CONTRACTS_INCONSISTENT",
                      [e["event"] for e in report.events])


class TestIntegrationMustProveItHappened(unittest.TestCase):
    """"I finished" and "I did it" were the same signal in the one step that
    cannot be undone.

    `integrate` declared no outputs, so there was no contract to verify and the
    engine marked it SUCCEEDED on a clean exit. On its first live run the
    architect assembled the files, ran the audit itself rather than trusting the
    upstream contract's own "100/100", found the step's success predicate unmet
    and deliberately did not commit - saying so plainly. The ledger recorded
    SUCCEEDED, and `team-retro-check` then refused to certify closure, which is
    the only reason anyone would have noticed.

    Refusing to commit is a legitimate outcome. Reporting completion without
    saying which of the two happened is not.
    """

    #: A public destination: git will commit it, so a sha is required.
    PUBLIC = "ecosystems/demo/"
    #: A private one: .gitignore marks ecosystems/_local as never committed, so
    #: integration means materialising the files, not committing them.
    PRIVATE = "ecosystems/_local/demo/"

    def _record(self, **overrides):
        payload = {"target_path": self.PUBLIC,
                   "files_written": ["ecosystems/demo/agents/cs-a.md"],
                   "integrated": True, "commit_sha": "a" * 40,
                   "blocked_by": [],
                   "verification": {"loop_auditor": "100 HARDENED"}}
        payload.update(overrides)
        return payload

    def _verify(self, **overrides):
        return contract_verifier.verify("H7", self._record(**overrides),
                                        repo_root=REPO_ROOT)

    def test_a_real_integration_passes(self):
        result = self._verify()
        self.assertTrue(result.passed, result.findings)
        self.assertTrue(result.measurements["integrated"])

    def test_a_considered_refusal_does_not_advance_the_graph(self):
        """The exact shape of the live run: assembled, audited, did not commit."""
        result = self._verify(
            integrated=False, commit_sha="",
            blocked_by=["success_predicate not met: H4 is PASS_WITH_RISKS with "
                        "two HIGH findings open"])
        self.assertFalse(result.passed)
        self.assertTrue(any("blocked by" in f for f in result.findings),
                        result.findings)

    def test_a_refusal_with_no_reason_is_rejected(self):
        result = self._verify(integrated=False, commit_sha="", blocked_by=[])
        self.assertFalse(result.passed)
        self.assertTrue(any("must say why" in f for f in result.findings),
                        result.findings)

    def test_claiming_a_commit_without_a_sha_is_rejected(self):
        """An unverifiable claim about an irreversible act is not evidence."""
        result = self._verify(commit_sha="")
        self.assertFalse(result.passed)
        self.assertTrue(any("commit_sha" in f for f in result.findings),
                        result.findings)

    def test_a_private_destination_needs_no_commit(self):
        """The contradiction three live attempts refused to resolve.

        The brief targeted ecosystems/_local/<project>/ while .gitignore marks
        that tree "never committed", and the step demanded a commit. The agent
        cited the policy and stopped, three times, correctly - the task was
        impossible as specified. A private ecosystem is integrated by existing
        where it lives.
        """
        result = contract_verifier.verify("H7", self._record(
            target_path=self.PRIVATE,
            files_written=["ecosystems/_local/demo/agents/cs-a.md"],
            commit_sha=""), repo_root=REPO_ROOT)
        self.assertTrue(result.passed, result.findings)
        self.assertFalse(result.measurements["target_committable"])

    def test_git_decides_which_kind_of_destination_it_is(self):
        """Asked of git, not of the agent whose task depends on the answer."""
        self.assertFalse(
            contract_verifier.target_is_committable(self.PRIVATE, REPO_ROOT))
        self.assertTrue(
            contract_verifier.target_is_committable(self.PUBLIC, REPO_ROOT))

    def test_an_integration_that_wrote_nothing_is_rejected(self):
        self.assertFalse(self._verify(files_written=[]).passed)

    def test_staging_requires_the_record_to_be_complete(self):
        ok, errors = wr.ContractValidator.validate("H7", {"target_path": "x/"})
        self.assertFalse(ok)
        self.assertTrue(any("files_written" in e for e in errors), errors)

    def test_the_workflow_asks_integrate_for_this_record(self):
        """The step must declare the output, or none of the above runs."""
        step = load_dag().steps["integrate"]
        self.assertIn("H7_Integration_Record", step.get("outputs") or [],
                      "the irreversible step must owe a contract like any other")


class TestHumanRejectionReturnsWork(unittest.TestCase):
    """The most authoritative evaluator was the only one who could not send work back.

    An audit FAIL reopens the producers. A human REJECT recorded a row and
    stopped: the gate stayed unapproved, the run halted on it on every
    subsequent invocation, and the reason the human gave reached nobody. That is
    the wrong asymmetry - a person refusing an integration usually knows exactly
    what has to change.
    """

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bsp-reject-")
        self.db = os.path.join(self.tmp, "state.db")
        self.persistence = wr.StatePersistenceEngine(db_path=self.db)
        self.dag = load_dag()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _engine(self, rejections):
        return bsp.BSPOrchestrator(
            self.dag, hc.SimulatedHarnessAdapter(),
            persistence=self.persistence, rejections=rejections)

    def _rejection(self, rationale="H2 and H3 contradict each other"):
        return {"integrate": {"decision": "REJECTED", "approver": "chris",
                              "rationale": rationale,
                              "decided_at": "2099-01-01 00:00:00"}}

    def test_a_rejection_reopens_the_producers_it_names(self):
        report = bsp.RunReport()
        completed = {"design-agents", "engineer-prompts", "security-audit"}
        self._engine(self._rejection())._apply_human_rejections(report, completed)

        self.assertNotIn("design-agents", completed)
        self.assertNotIn("engineer-prompts", completed)
        self.assertIn("EVT_HUMAN_REJECTION_APPLIED",
                      [e["event"] for e in report.events])

    def test_the_rationale_reaches_the_producer(self):
        """A refusal without its reason is just a closed door."""
        engine = self._engine(self._rejection("the consolidator may not read the diff"))
        engine._apply_human_rejections(bsp.RunReport(), {"design-agents"})
        pending = engine._pending_remediation.get("design-agents") or {}
        defects = pending.get("defects") or []
        self.assertTrue(any("may not read the diff" in str(d.get("finding", ""))
                            for d in defects), defects)
        self.assertEqual(pending["metadata"]["auditor_role"], "human-reviewer")

    def test_a_rejection_already_answered_does_not_reopen_again(self):
        """Otherwise one decision reopens the same work on every invocation."""
        self.persistence.register_tasks(self.dag.name, 1, [{"id": "design-agents"}])
        self.persistence.stage_artifact(
            "design-agents", 1, "H2",
            {"agent_name": "cs-x", "spec_markdown": "# cs-x",
             "tool_schema": {"name": "noop"},
             "exit_conditions": {k: "v" for k in
                                 ("max_iterations", "no_progress", "oscillation",
                                  "budget", "success_predicate",
                                  "escalation_trigger")}})
        self.persistence.commit_superstep(1, ["design-agents"])

        stale = {"integrate": {"decision": "REJECTED", "approver": "chris",
                               "rationale": "old objection",
                               "decided_at": "2000-01-01 00:00:00"}}
        completed = {"design-agents"}
        self._engine(stale)._apply_human_rejections(bsp.RunReport(), completed)
        self.assertIn("design-agents", completed,
                      "work redone after the rejection answers it")

    def test_an_approval_reopens_nothing(self):
        approved = {"integrate": {"decision": "APPROVED", "approver": "chris",
                                  "rationale": "", "decided_at": "2099-01-01"}}
        completed = {"design-agents", "engineer-prompts"}
        # Only REJECTED records are passed in by the CLI; an approval reaching
        # here by mistake must still not send work back.
        engine = bsp.BSPOrchestrator(
            self.dag, hc.SimulatedHarnessAdapter(),
            persistence=self.persistence,
            rejections={k: v for k, v in approved.items()
                        if v["decision"] == "REJECTED"})
        engine._apply_human_rejections(bsp.RunReport(), completed)
        self.assertEqual(completed, {"design-agents", "engineer-prompts"})


class TestRemediationCarriesTheArtifact(unittest.TestCase):
    """A worker told what to fix must also be given what to fix.

    The mandate carried the defects and nothing else. On the Phase 4 live run a
    human rejected the inventory with "change nothing else"; the architect, in a
    fresh worktree, had no previous inventory to keep and regenerated it. Only
    12 of 29 criteria survived unchanged, and four the human never mentioned
    changed or disappeared.
    """

    H1 = {"components": [{"id": "C1", "type": "agent", "agent_name": "cs-x",
                          "assigned_role": "cs-agent-designer",
                          "acceptance_criteria": [
                              {"id": "AC1", "check": "file_exists",
                               "target": "agents/cs-x.md"}]}],
          "budget_total": 15, "budget_unit": "dispatches"}

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bsp-carry-")
        self.persistence = wr.StatePersistenceEngine(
            db_path=os.path.join(self.tmp, "state.db"))
        self.dag = load_dag()

    def tearDown(self):
        self.persistence.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_a_human_rejection_hands_the_producer_its_contract(self):
        self.persistence.register_tasks(self.dag.name, 1, [{"id": "component-inventory"}])
        ok, errors = self.persistence.stage_artifact("component-inventory", 1, "H1",
                                                     self.H1)
        assert ok, errors
        self.persistence.commit_superstep(1, ["component-inventory"])
        engine = bsp.BSPOrchestrator(
            self.dag, hc.SimulatedHarnessAdapter(), persistence=self.persistence,
            rejections={"manifest-gate": {
                "decision": "REJECTED", "approver": "demo-approver",
                "rationale": "add one criterion; change nothing else",
                "decided_at": "2099-01-01 00:00:00"}})
        engine._apply_human_rejections(bsp.RunReport(), {"component-inventory"})

        pending = engine._pending_remediation["component-inventory"]
        self.assertEqual([c["payload"] for c in pending["previous_contracts"]],
                         [self.H1])
        self.assertTrue(any("change nothing else" in d.get("finding", "")
                            for d in pending["defects"]))

    def test_a_self_remediation_hands_back_the_rejected_contract(self):
        class Recording(hc.SimulatedHarnessAdapter):
            def compile_remediation(self, task_id, defect_report, step=None,
                                    superstep=0):
                self.reports = getattr(self, "reports", []) + [defect_report]
                return hc.SimulatedHarnessAdapter.compile_remediation(
                    self, task_id, defect_report, step=step, superstep=superstep)

        adapter = Recording()
        bsp.BSPOrchestrator(self.dag, adapter, persistence=self.persistence,
                            approved=all_gate_ids(self.dag), repo_root=REPO_ROOT,
                            no_progress_limit=1).run()
        first = adapter.reports[0]
        payload = first["previous_contracts"][0]["payload"]
        self.assertIn("Simulated agent specification", payload["spec_markdown"],
                      "the rejected first draft is what the producer patches")
        logged = self.persistence.conn.execute(
            "SELECT defect_report_json FROM audit_feedback_log;").fetchall()
        self.assertTrue(logged)
        self.assertFalse(any("previous_contracts" in row[0] for row in logged),
                         "the audit trail must not store a copy of every payload")

    def test_the_prompt_shows_the_contract_to_patch(self):
        import claude_code_adapter as cca
        prompt = cca.ClaudeCodeHarnessAdapter(repo_root=REPO_ROOT)._build_prompt({
            "id": "component-inventory",
            "_remediation": {"defects": [{"defect_id": "D1", "finding": "add AC9"}],
                             "metadata": {"attempt_number": 1, "max_attempts": 3},
                             "previous_contracts": [{"contract_type": "H1",
                                                     "contract_id": "H1_x_2",
                                                     "payload": {"keep": "this"}}]}})
        self.assertIn("Patch it", prompt)
        self.assertIn('<previous_contract type="H1" id="H1_x_2">', prompt)
        self.assertIn('"keep": "this"', prompt)


class TestFailuresReachTheLedger(unittest.TestCase):
    """A task that ran and was refused must not be left looking un-attempted."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="bsp-failstate-")
        self.db = os.path.join(self.tmp, "state.db")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_a_failed_task_is_recorded_as_failed_not_pending(self):
        dag = load_dag()
        persistence = wr.StatePersistenceEngine(db_path=self.db)
        bsp.BSPOrchestrator(
            dag, hc.SimulatedHarnessAdapter(fail_tasks=["design-agents"]),
            persistence=persistence, approved=all_gate_ids(dag),
            verify_acceptance=False, no_progress_limit=1).run()

        row = persistence.conn.execute(
            "SELECT state FROM execution_ledger WHERE task_id = ?;",
            ("design-agents",)).fetchone()
        self.assertIsNotNone(row, "the task never reached the ledger at all")
        self.assertEqual(
            row[0], "FAILED",
            "a task that ran and failed must not be left PENDING - that reads "
            "as never attempted, which is worse than a recorded failure")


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
