#!/usr/bin/env python3
"""An approval binds what the human saw, and reaches the step it authorises.

Written for wave W1 of the Phase 4 continuation. Each class encodes one defect
measured on the full live run (`.workflow_full.db`, 2026-09-24):

- The manifest-gate approval carried hash a63f36... while the inventory it
  approved had checksum f86ed7... Governance spec 6.2 requires "the step
  definition plus the manifest or artifact under review"; only the step
  definition was hashed.
- The engine read approvals once, before the first superstep. If an audit
  reopened producers during the run, the approval would have kept covering
  contracts that had since been replaced.
- `integrate` was told to proceed only if its risks "were accepted at the human
  gate", and it could not see the gate. It declined, correctly. The remediation
  loop then sent the refusal back as a defect, and the second attempt
  integrated, calling the machine's rejection "the acceptance of record".

Every test runs against a temporary database. Nothing here reads or mutates the
repository's ledgers.

Python 3.8+ standard library only. ASCII only.
"""

import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
WORKFLOW = os.path.join(REPO_ROOT, "workflows", "team-development.md")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import bsp_engine as bsp          # noqa: E402
import claude_code_adapter as cca  # noqa: E402
import contract_verifier          # noqa: E402
import harness_contract as hc     # noqa: E402
import workflow_runner as wr      # noqa: E402

APPROVER = "demo-approver"

EXITS = {k: "declared" for k in ("max_iterations", "no_progress", "oscillation",
                                 "budget", "success_predicate",
                                 "escalation_trigger")}

H1 = {"components": [{"id": "C1", "assigned_role": "cs-agent-designer",
                      "acceptance_criteria": [
                          {"id": "AC1", "check": "file_exists",
                           "target": "agents/cs-x.md"}]}],
      "budget_total": 20, "budget_unit": "dispatches"}
H2 = {"agent_name": "cs-x", "spec_markdown": "# cs-x",
      "tool_schema": {"name": "noop"}, "exit_conditions": dict(EXITS)}
H3 = {"agent_name": "cs-x", "system_prompt": "p",
      "eval_set": [{"input": "i", "expected": "o"}],
      "baseline_scores": {"relevance": 0.9, "faithfulness": 0.9}}
#: The shape of the live verdict: PASS_WITH_RISKS, findings without defect ids.
H4_RISKS = {"target_component": "cs-x", "verdict": "PASS_WITH_RISKS", "score": 80,
            "findings": [
                {"component": "cs-pr-reviewer", "severity": "HIGH",
                 "description": "diff text reaches a reasoning step"},
                {"component": "cs-review-consolidator", "severity": "HIGH",
                 "description": "finding text reaches the verdict"},
                {"component": "cs-review-consolidator", "severity": "MEDIUM",
                 "description": "escaping is asserted, not exercised"}],
            "remediation_hints": []}
H4_CLEAN = {"target_component": "cs-x", "verdict": "PASS", "score": 100,
            "findings": [], "remediation_hints": []}

ALL_RISKS = ["RISK-001", "RISK-002", "RISK-003"]


def load_dag():
    with open(WORKFLOW, encoding="utf-8") as fh:
        return wr.WorkflowDAG(fh.read())


class LedgerCase(unittest.TestCase):
    """A temporary ledger, with helpers to commit contracts into it."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="approval-binding-")
        self.db = os.path.join(self.tmp, "state.db")
        self.persistence = wr.StatePersistenceEngine(db_path=self.db)
        self.dag = load_dag()

    def tearDown(self):
        self.persistence.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def commit(self, task_id, contract_type, payload, superstep):
        self.persistence.register_tasks(self.dag.name, superstep, [{"id": task_id}])
        ok, errors = self.persistence.stage_artifact(task_id, superstep,
                                                     contract_type, payload)
        # A fixture rejected by staging would make a test pass or fail for a
        # reason that has nothing to do with it.
        assert ok, "fixture rejected by staging: %s" % errors
        self.persistence.commit_superstep(superstep, [task_id])

    def seed_upstream(self, h4=None):
        """Every contract the two gates review, as a finished run leaves them."""
        self.commit("component-inventory", "H1", H1, 1)
        self.commit("design-agents", "H2", H2, 2)
        self.commit("engineer-prompts", "H3", H3, 3)
        self.commit("security-audit", "H4", h4 or H4_RISKS, 4)

    def decide(self, task_id, decision="APPROVED", accepted=None,
               rationale="reviewed"):
        return wr.decide_gate(self.dag, task_id, decision, APPROVER,
                              rationale=rationale, accepted_risks=accepted,
                              db_path=self.db, persistence=self.persistence)

    def approval_rows(self):
        conn = sqlite3.connect(self.db)
        try:
            return conn.execute("SELECT task_id, decision FROM approval_log "
                                "ORDER BY approval_id;").fetchall()
        finally:
            conn.close()

    def source(self):
        return wr.ApprovalSource(self.db, self.persistence)


class TestApprovalMaterial(LedgerCase):
    """Spec 6.2: the step definition plus the artifact under review."""

    def test_a_gate_that_reviews_nothing_keeps_its_old_hash(self):
        """Approvals recorded before this change, for such a gate, stay valid."""
        step = {"id": "plain-gate", "type": "gate", "requires_approval": True}
        material = wr.approval_material(step, self.persistence)
        self.assertEqual(material["sha256"], wr.step_payload_sha256(step))
        self.assertEqual(material["reviewed_contracts"], [])

    def test_the_reviewed_inventory_is_part_of_the_material(self):
        self.commit("component-inventory", "H1", H1, 1)
        step = self.dag.steps["manifest-gate"]
        material = wr.approval_material(step, self.persistence)
        self.assertNotEqual(material["sha256"], wr.step_payload_sha256(step))
        self.assertEqual([c["contract_id"] for c in material["reviewed_contracts"]],
                         ["H1_component-inventory_1"])
        self.assertEqual(len(material["reviewed_contracts"][0]["sha256"]), 64)

    def test_a_regenerated_inventory_changes_the_material(self):
        self.commit("component-inventory", "H1", H1, 1)
        step = self.dag.steps["manifest-gate"]
        before = wr.approval_material(step, self.persistence)["sha256"]
        changed = dict(H1, budget_total=40)
        self.commit("component-inventory", "H1", changed, 2)
        self.assertNotEqual(before,
                            wr.approval_material(step, self.persistence)["sha256"])

    def test_an_unproduced_contract_is_reported_missing(self):
        material = wr.approval_material(self.dag.steps["manifest-gate"],
                                        self.persistence)
        self.assertEqual(material["missing"], ["H1"])

    def test_the_workflow_gates_declare_what_they_review(self):
        """Without `inputs` a gate binds nothing, and --reject reopens no one."""
        self.assertEqual(
            wr.reviewed_contract_types(self.dag.steps["manifest-gate"]),
            ["H1_Component_Inventory"])
        self.assertIn("H4_Audit_Verdict",
                      wr.reviewed_contract_types(self.dag.steps["integrate"]))


class TestDecisionsBindWhatWasSeen(LedgerCase):

    def test_a_gate_cannot_be_approved_before_its_inventory_exists(self):
        """Approving it early would be blanket consent to any later inventory."""
        with self.assertRaises(wr.ApprovalError) as ctx:
            self.decide("manifest-gate")
        self.assertIn("H1", str(ctx.exception))
        self.assertEqual(self.approval_rows(), [], "a refused decision is not recorded")

    def test_an_approval_names_the_inventory_it_covers(self):
        self.commit("component-inventory", "H1", H1, 1)
        self.decide("manifest-gate")
        record = wr.latest_approval("manifest-gate", self.db)
        self.assertEqual(
            [c["contract_id"] for c in record["binding"]["reviewed_contracts"]],
            ["H1_component-inventory_1"])
        self.assertTrue(self.source().valid_record(self.dag.steps["manifest-gate"]))

    def test_a_regenerated_inventory_voids_the_approval(self):
        """The live defect: a new H1 would have ridden on the old signature."""
        self.commit("component-inventory", "H1", H1, 1)
        self.decide("manifest-gate")
        self.commit("component-inventory", "H1", dict(H1, budget_total=40), 2)
        self.assertIsNone(self.source().valid_record(self.dag.steps["manifest-gate"]))
        self.assertNotIn("manifest-gate",
                         wr.approved_task_ids(self.dag, self.db, self.persistence))
        _, awaiting = self.dag.get_frontier(
            {"discovery", "component-inventory"},
            wr.approved_task_ids(self.dag, self.db, self.persistence))
        self.assertIn("manifest-gate", [s["id"] for s in awaiting])

    def test_a_rejection_binds_what_was_rejected(self):
        self.commit("component-inventory", "H1", H1, 1)
        result = self.decide("manifest-gate", "REJECTED",
                             rationale="C2 is assigned to a role that cannot build it")
        self.assertEqual(result["decision"], "REJECTED")
        record = wr.latest_approval("manifest-gate", self.db)
        self.assertEqual(record["binding"]["accepted_risks"], [])

    def test_a_batch_with_a_bad_rejection_writes_nothing(self):
        """Fields are checked before any write, not while writing."""
        self.commit("component-inventory", "H1", H1, 1)
        with self.assertRaises(wr.ApprovalError):
            wr.prepare_gate_decision(self.dag, "manifest-gate", "REJECTED",
                                     APPROVER, rationale="",
                                     persistence=self.persistence)
        self.assertEqual(self.approval_rows(), [])


class TestRisksAreAcceptedOneByOne(LedgerCase):
    """Coverage is a set difference, so code computes it; the agent is not asked."""

    def test_the_live_verdict_yields_positional_ids(self):
        risks = contract_verifier.outstanding_risks(H4_RISKS)
        self.assertEqual([r["risk_id"] for r in risks], ALL_RISKS)
        self.assertEqual([r["severity"] for r in risks], ["HIGH", "HIGH", "MEDIUM"])

    def test_auditor_ids_are_kept_and_duplicates_are_split(self):
        risks = contract_verifier.outstanding_risks({"findings": [
            {"severity": "HIGH", "defect_id": "SEC-1", "description": "a"},
            {"severity": "MEDIUM", "defect_id": "SEC-1", "description": "b"},
            {"severity": "LOW", "defect_id": "SEC-9", "description": "ignored"},
            {"severity": "CRITICAL", "description": "blocks, not a risk"}]})
        self.assertEqual([r["risk_id"] for r in risks], ["SEC-1", "SEC-1-2"])

    def test_the_acceptance_gate_reports_the_same_ids(self):
        """One definition: the ids shown at the gate are the ids accepted there."""
        result = contract_verifier.verify("H4", H4_RISKS, repo_root=REPO_ROOT)
        self.assertEqual([d["defect_id"] for d in result.measurements["risk_details"]],
                         ALL_RISKS)

    def test_approving_without_accepting_the_risks_is_refused(self):
        self.seed_upstream()
        with self.assertRaises(wr.ApprovalError) as ctx:
            self.decide("integrate")
        for risk_id in ALL_RISKS:
            self.assertIn(risk_id, str(ctx.exception))
        self.assertEqual(self.approval_rows(), [])

    def test_a_partial_acceptance_names_what_is_missing(self):
        self.seed_upstream()
        with self.assertRaises(wr.ApprovalError) as ctx:
            self.decide("integrate", accepted=["RISK-001", "RISK-002"])
        self.assertIn("RISK-003", str(ctx.exception))
        self.assertNotIn("RISK-001 (", str(ctx.exception))

    def test_an_unknown_id_is_refused(self):
        self.seed_upstream()
        with self.assertRaises(wr.ApprovalError) as ctx:
            self.decide("integrate", accepted=ALL_RISKS + ["RISK-009"])
        self.assertIn("RISK-009", str(ctx.exception))

    def test_accepting_every_risk_records_each_one(self):
        self.seed_upstream()
        result = self.decide("integrate", accepted=ALL_RISKS)
        self.assertEqual(result["accepted_risks"],
                         ["H4_security-audit_4:%s" % r for r in ALL_RISKS])
        record = self.source().valid_record(self.dag.steps["integrate"])
        self.assertTrue(record["all_risks_accepted"])
        self.assertTrue(all(r["accepted"] for r in record["risks"]))

    def test_a_superseded_verdict_needs_no_acceptance(self):
        """Only the current verdict reaches the step, so only its risks count."""
        self.seed_upstream()
        self.commit("security-audit", "H4", dict(H4_RISKS, score=81), 5)
        result = self.decide("integrate", accepted=ALL_RISKS)
        self.assertEqual(result["accepted_risks"],
                         ["H4_security-audit_5:%s" % r for r in ALL_RISKS])

    def test_a_bare_id_shared_by_two_verdicts_is_ambiguous(self):
        """Two auditors, both current: a bare id names two different risks."""
        self.seed_upstream()
        self.commit("second-audit", "H4", dict(H4_RISKS, score=81), 5)
        with self.assertRaises(wr.ApprovalError) as ctx:
            self.decide("integrate", accepted=ALL_RISKS)
        self.assertIn("more than one", str(ctx.exception))
        keys = ["%s:%s" % (cid, r)
                for cid in ("H4_security-audit_4", "H4_second-audit_5")
                for r in ALL_RISKS]
        self.assertTrue(self.decide("integrate", accepted=keys))

    def test_risks_cannot_be_accepted_by_rejecting(self):
        self.seed_upstream()
        with self.assertRaises(wr.ApprovalError):
            self.decide("integrate", "REJECTED", accepted=["RISK-001"],
                        rationale="no")

    def test_an_approval_without_a_binding_fails_closed_on_risks(self):
        """A legacy row accepted no risk by id, so it cannot cover one."""
        self.seed_upstream()
        step = self.dag.steps["integrate"]
        material = wr.approval_material(step, self.persistence)
        wr.record_approval("integrate", "APPROVED", APPROVER, rationale="legacy",
                           workflow_name=self.dag.name,
                           payload_sha256=material["sha256"], db_path=self.db)
        self.assertIsNone(self.source().valid_record(step))


class TestApprovalIsCheckedAtDispatchTime(LedgerCase):
    """Spec 6.2: "If that hash no longer matches at dispatch time, the approval
    is void and the step returns to AWAITING_APPROVAL"."""

    def engine(self, adapter, **kwargs):
        kwargs.setdefault("verify_acceptance", True)
        return bsp.BSPOrchestrator(self.dag, adapter, persistence=self.persistence,
                                   approval_source=self.source(),
                                   repo_root=REPO_ROOT, **kwargs)

    @staticmethod
    def dispatched(adapter):
        return {tid for batch in adapter.dispatched for tid in batch["task_ids"]}

    def test_an_approved_integration_runs_with_its_decision_attached(self):
        self.seed_upstream()
        self.decide("manifest-gate")
        self.decide("integrate", accepted=ALL_RISKS,
                    rationale="the three risks are accepted")
        adapter = hc.SimulatedHarnessAdapter()
        report = self.engine(adapter, seed_completed={"discovery"}).run()

        self.assertEqual(report.exit_condition, bsp.EXIT_SUCCESS, report.reason)
        decisions = adapter.workers["integrate"]["step"]["_gate_decisions"]
        own = [d for d in decisions if d["gate"] == "integrate"][0]
        self.assertEqual(own["approver"], APPROVER)
        self.assertEqual(own["rationale"], "the three risks are accepted")
        self.assertEqual(len(own["risks"]), 3)
        self.assertTrue(all(r["accepted"] for r in own["risks"]))

    def test_an_approval_lapses_when_an_audit_replaces_its_verdict_mid_run(self):
        self.seed_upstream()
        self.decide("manifest-gate")
        self.decide("integrate", accepted=ALL_RISKS)
        # Valid before the run: the test would pass vacuously otherwise.
        self.assertTrue(self.source().valid_record(self.dag.steps["integrate"]))
        # The audit re-runs in this run and commits a fresh verdict.
        self.persistence.mark_task_state("security-audit", "PENDING")
        adapter = hc.SimulatedHarnessAdapter()
        report = self.engine(adapter, seed_completed={"discovery"}).run()

        self.assertEqual(report.exit_condition, bsp.EXIT_ESCALATION, report.reason)
        self.assertEqual(report.awaiting_approval, ["integrate"])
        self.assertIn("lapsed", report.reason)
        self.assertIn("EVT_APPROVAL_LAPSED", [e["event"] for e in report.events])
        self.assertIn("security-audit", self.dispatched(adapter))
        self.assertNotIn("integrate", self.dispatched(adapter),
                         "an approval over the old verdict must not dispatch "
                         "the irreversible step over the new one")

    def test_a_snapshot_of_approvals_would_have_dispatched_it(self):
        """The hole, shown on the same scenario: a set taken before the run."""
        self.seed_upstream()
        self.persistence.mark_task_state("security-audit", "PENDING")
        adapter = hc.SimulatedHarnessAdapter()
        bsp.BSPOrchestrator(self.dag, adapter, persistence=self.persistence,
                            approved={"manifest-gate", "integrate"},
                            seed_completed={"discovery"}, repo_root=REPO_ROOT,
                            verify_acceptance=True).run()
        self.assertIn("integrate", self.dispatched(adapter))

    def test_a_snapshot_is_ignored_when_a_source_governs(self):
        """No approval is recorded, so nothing is approved and nothing lapsed."""
        self.commit("component-inventory", "H1", H1, 1)
        report = self.engine(hc.SimulatedHarnessAdapter(),
                             approved={"manifest-gate", "integrate"},
                             seed_completed={"discovery"}).run()
        self.assertEqual(report.awaiting_approval, ["manifest-gate"])
        self.assertNotIn("EVT_APPROVAL_LAPSED", [e["event"] for e in report.events])

    def test_the_manifest_decision_reaches_the_steps_it_authorises(self):
        self.commit("component-inventory", "H1", H1, 1)
        self.decide("manifest-gate", rationale="two components, budget 20")
        adapter = hc.SimulatedHarnessAdapter()
        self.engine(adapter, seed_completed={"discovery"},
                    verify_acceptance=False).run()

        decisions = adapter.workers["design-agents"]["step"]["_gate_decisions"]
        self.assertEqual([d["gate"] for d in decisions], ["manifest-gate"])
        self.assertEqual(decisions[0]["rationale"], "two components, budget 20")
        self.assertEqual([c["contract_id"] for c in decisions[0]["reviewed_contracts"]],
                         ["H1_component-inventory_1"])
        self.assertNotIn("_gate_decisions",
                         adapter.workers["security-audit"]["step"],
                         "only a step a gate authorises directly carries its decision")


class _FixesThenRefuses(hc.SimulatedHarnessAdapter):
    """First an integration with a defect; after remediation, a refusal."""

    def collect_contract_envelope(self, task_id):
        envelope = hc.SimulatedHarnessAdapter.collect_contract_envelope(self, task_id)
        if task_id != "integrate":
            return envelope
        payload = dict(envelope["payload"])
        if not self.remediations.get(task_id):
            payload["files_written"] = []
        else:
            payload.update(integrated=False, commit_sha="",
                           blocked_by=["on a second look the risk is not acceptable"])
        return hc.build_envelope(task_id, envelope["contract_type"], payload,
                                 producer=self.workers[task_id]["agent_name"])


class TestARefusalIsNotADefect(LedgerCase):

    def engine(self, adapter):
        return bsp.BSPOrchestrator(self.dag, adapter, persistence=self.persistence,
                                   approval_source=self.source(),
                                   seed_completed={"discovery"},
                                   repo_root=REPO_ROOT, verify_acceptance=True)

    def ready(self):
        self.seed_upstream(h4=H4_CLEAN)
        self.decide("manifest-gate")
        self.decide("integrate")

    def ledger_row(self, task_id):
        return self.persistence.conn.execute(
            "SELECT state, error_summary FROM execution_ledger WHERE task_id=?;",
            (task_id,)).fetchone()

    def test_a_refusal_is_recognised_and_a_failure_is_not(self):
        self.assertIsNone(contract_verifier.refusal_reason("H7", {"integrated": True}))
        self.assertIn("risk not accepted", contract_verifier.refusal_reason(
            "H7", {"integrated": False, "blocked_by": ["risk not accepted"]}))
        self.assertIn("no blocking condition", contract_verifier.refusal_reason(
            "H7", {"integrated": False, "blocked_by": []}))
        self.assertIsNone(contract_verifier.refusal_reason("H2", {"integrated": False}))

    def test_a_refusal_escalates_and_is_never_remediated(self):
        """The live defect, replayed at zero cost."""
        self.ready()
        adapter = hc.SimulatedHarnessAdapter(refusing_integrations=["integrate"])
        report = self.engine(adapter).run()

        self.assertEqual(report.exit_condition, bsp.EXIT_ESCALATION, report.reason)
        self.assertEqual(report.escalations[0]["kind"], "refusal")
        self.assertIn("declined to proceed", report.reason)
        self.assertEqual(adapter.remediations, {},
                         "a refusal was sent back to the worker as a defect")
        self.assertNotIn("EVT_REMEDIATION_DISPATCHED",
                         [e["event"] for e in report.events])
        state, summary = self.ledger_row("integrate")
        self.assertEqual(state, "ESCALATED")
        self.assertIn("simulated refusal", summary)
        self.assertEqual(self.persistence.get_committed_contracts(["H7"]), [])
        self.assertNotIn("team-retro-check",
                         {t for b in adapter.dispatched for t in b["task_ids"]})

    def test_a_refusal_after_a_remediated_defect_also_escalates(self):
        """A fixed defect earns a retry; the decision after it earns a human."""
        self.ready()
        adapter = _FixesThenRefuses()
        report = self.engine(adapter).run()

        self.assertEqual(adapter.remediations, {"integrate": 1},
                         "the defect is remediated once, the refusal never")
        self.assertEqual(report.escalations[0]["kind"], "refusal")
        self.assertEqual(self.ledger_row("integrate")[0], "ESCALATED",
                         "an escalation must not be overwritten as FAILED")


class TestTheDecisionReachesThePrompt(unittest.TestCase):

    def prompt(self, task):
        return cca.ClaudeCodeHarnessAdapter(repo_root=REPO_ROOT)._build_prompt(task)

    def decision(self, rationale="the three risks are accepted"):
        return {"gate": "integrate", "decision": "APPROVED", "approver": APPROVER,
                "decided_at": "2026-09-24 00:55:40", "rationale": rationale,
                "reviewed_contracts": [{"contract_id": "H4_security-audit_4",
                                        "contract_type": "H4", "sha256": "a" * 64}],
                "risks": [{"key": "H4_security-audit_4:RISK-001",
                           "risk_id": "RISK-001", "severity": "HIGH",
                           "component": "cs-pr-reviewer",
                           "finding": "diff text reaches a reasoning step",
                           "accepted": True}],
                "all_risks_accepted": True}

    def test_the_human_decision_is_rendered_as_the_acceptance_of_record(self):
        prompt = self.prompt({"id": "integrate", "requires_approval": True,
                              "_approved": True, "outputs": ["H7_Integration_Record"],
                              "_gate_decisions": [self.decision()]})
        self.assertIn("<human_gate_decisions>", prompt)
        self.assertIn("acceptance of record", prompt)
        self.assertIn('"%s"' % APPROVER, prompt)
        self.assertIn("the three risks are accepted", prompt)
        self.assertIn("[accepted] H4_security-audit_4:RISK-001", prompt)

    def test_no_decision_means_no_block(self):
        self.assertNotIn("<human_gate_decisions>", self.prompt({"id": "discovery"}))

    def test_free_text_stays_ascii(self):
        # Built at run time: the sample must be non-ASCII, and the source must
        # not be (C7 reads a literal's value, not the escape that spells it).
        rationale = ("risks accepted after review by Jos" + chr(0xE9) + " " +
                     chr(0x2192) + " ship")
        prompt = self.prompt({"id": "integrate", "_gate_decisions": [
            self.decision(rationale=rationale)]})
        block = prompt[prompt.index("<human_gate_decisions>"):]
        self.assertTrue(all(ord(ch) < 128 for ch in block), "non-ASCII in the block")

    def test_the_integration_note_says_a_refusal_is_not_retried(self):
        note = cca.ClaudeCodeHarnessAdapter._schema_notes("H7")
        self.assertIn("never", note)
        self.assertIn("defect to fix", note)


class TestFrontEndsShareOnePath(LedgerCase):
    """The CLI and the IPC protocol record decisions through one validation."""

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, "-B", os.path.join(SCRIPTS_DIR, "workflow_runner.py"),
             "--workflow", WORKFLOW, "--db", self.db] + list(args),
            cwd=REPO_ROOT, capture_output=True, text=True, timeout=120,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))

    def test_the_cli_refuses_an_approval_that_accepts_no_risk(self):
        self.seed_upstream()
        proc = self.run_cli("--approve", "integrate", "--approver", APPROVER)
        self.assertEqual(proc.returncode, 1, proc.stderr)
        for risk_id in ALL_RISKS:
            self.assertIn(risk_id, proc.stderr)
        self.assertEqual(self.approval_rows(), [])

    def test_the_cli_refuses_an_unknown_risk_id(self):
        self.seed_upstream()
        args = ["--approve", "integrate", "--approver", APPROVER]
        for risk_id in ALL_RISKS + ["RISK-009"]:
            args += ["--accept-risk", risk_id]
        proc = self.run_cli(*args)
        self.assertEqual(proc.returncode, 1, proc.stderr)
        self.assertIn("RISK-009", proc.stderr)
        self.assertEqual(self.approval_rows(), [])

    def test_the_cli_records_an_approval_that_accepts_every_risk(self):
        self.seed_upstream()
        args = ["--approve", "integrate", "--approver", APPROVER, "--json"]
        for risk_id in ALL_RISKS:
            args += ["--accept-risk", risk_id]
        proc = self.run_cli(*args)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(len(json.loads(proc.stdout)[0]["accepted_risks"]), 3)
        self.assertEqual(self.approval_rows(), [("integrate", "APPROVED")])

    def test_the_gate_description_lists_ids_a_human_can_type(self):
        self.seed_upstream()
        described = wr.describe_gate(self.dag.steps["integrate"], self.persistence)
        self.assertEqual([r["label"] for r in described["risks"]], ALL_RISKS)
        self.assertEqual(len(described["reviewed_contracts"]), 3)

    def test_the_ipc_protocol_applies_the_same_rules(self):
        self.seed_upstream()
        commands = [
            {"cmd": "APPROVE_GATE", "task_id": "integrate", "approver": APPROVER},
            {"cmd": "APPROVE_GATE", "task_id": "integrate", "approver": APPROVER,
             "accepted_risks": ALL_RISKS},
            {"cmd": "QUIT"},
        ]
        proc = subprocess.run(
            [sys.executable, "-B", os.path.join(SCRIPTS_DIR, "workflow_runner.py"),
             "--workflow", WORKFLOW, "--db", self.db, "--ipc-ndjson"],
            input="".join(json.dumps(c) + "\n" for c in commands),
            cwd=REPO_ROOT, capture_output=True, text=True, timeout=120,
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        events = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
        names = [e["event"] for e in events]
        self.assertIn("EVT_ERROR", names)
        self.assertIn("EVT_APPROVAL_RECORDED", names)
        error = [e for e in events if e["event"] == "EVT_ERROR"][0]
        self.assertIn("RISK-001", error["payload"]["error"])
        self.assertEqual(self.approval_rows(), [("integrate", "APPROVED")])


class TestTheSchemaMovesToVersionThree(unittest.TestCase):
    """An additive column, on a database written by the previous version."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="approval-schema-")
        self.db = os.path.join(self.tmp, "v2.db")
        wr.StatePersistenceEngine(db_path=self.db).close()
        conn = sqlite3.connect(self.db)
        try:
            conn.execute("DROP TABLE approval_log;")
            conn.execute("""
                CREATE TABLE approval_log (
                    approval_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id TEXT NOT NULL, workflow_name TEXT NOT NULL,
                    superstep INTEGER NOT NULL DEFAULT 0,
                    decision TEXT NOT NULL CHECK (decision IN ('APPROVED','REJECTED')),
                    approver TEXT NOT NULL, rationale TEXT,
                    approved_payload_sha256 TEXT NOT NULL,
                    requested_at TIMESTAMP,
                    decided_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP);""")
            conn.execute("INSERT INTO approval_log (task_id, workflow_name, decision, "
                         "approver, rationale, approved_payload_sha256) VALUES "
                         "('manifest-gate', 'team-development', 'APPROVED', "
                         "'demo-approver', 'legacy', 'abc');")
            conn.execute("DELETE FROM schema_version;")
            conn.execute("INSERT INTO schema_version (version) VALUES (2);")
            conn.commit()
        finally:
            conn.close()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_a_version_two_ledger_is_read_without_migrating_it(self):
        record = wr.latest_approval("manifest-gate", self.db)
        self.assertEqual(record["rationale"], "legacy")
        self.assertIsNone(record["binding"])

    def test_opening_it_adds_the_column_and_keeps_every_row(self):
        wr.StatePersistenceEngine(db_path=self.db).close()
        conn = sqlite3.connect(self.db)
        try:
            columns = {r[1] for r in conn.execute("PRAGMA table_info(approval_log);")}
            version = conn.execute("SELECT version FROM schema_version;").fetchone()[0]
            rows = conn.execute("SELECT rationale FROM approval_log;").fetchall()
        finally:
            conn.close()
        self.assertIn("binding_json", columns)
        self.assertEqual(version, wr.SCHEMA_VERSION)
        self.assertEqual(rows, [("legacy",)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
