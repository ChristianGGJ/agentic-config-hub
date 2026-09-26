#!/usr/bin/env python3
"""The ledger is rendered from data, assignments are routable, budgets are metered.

Written for wave W3 of the Phase 4 continuation. Each class holds one fix to the
live run's findings:

- DEV-7's visible symptom: the architect restated the approved inventory in
  MANIFEST.md by hand, reducing seven criteria per component to two. The engine
  now renders the inventory and the iteration ledger from the run ledger.
- DEV-8, owner: the inventory gave an agent component to cs-prompt-engineer, a
  role the workflow never routes agent specs to. An assignment must be one the
  workflow can honour.
- DEV-8, budget: the inventory declared 20 "tool_calls", which nothing meters,
  and the specs turned it into per-PR runtime budgets. An engagement budget is
  now in dispatches, counted across every run, and it stops the team.
- A contract-less step (discovery) was re-dispatched on every resume.

The closing wave (W5) adds two found by the W4 live run:

- The rendered ledger said "0/3 audit cycles used" for components an audit had
  passed: a first-attempt acceptance leaves no row in the audit log.
- The integrator was judged by engagement criteria it was never shown.

Python 3.8+ standard library only. ASCII only. Every database is temporary.
"""

import os
import shutil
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
import contract_verifier as cv    # noqa: E402
import harness_contract as hc     # noqa: E402
import manifest_tables as mt      # noqa: E402
import workflow_runner as wr      # noqa: E402

EXITS = {k: "declared" for k in ("max_iterations", "no_progress", "oscillation",
                                 "budget", "success_predicate",
                                 "escalation_trigger")}
AGENT = hc.SIMULATED_COMPONENT


def load_dag():
    with open(WORKFLOW, encoding="utf-8") as fh:
        return wr.WorkflowDAG(fh.read())


def inventory(budget=20, role="cs-agent-designer", kind="agent", unit="dispatches",
              agent=AGENT, **extra):
    payload = {"components": [{
        "id": "C1", "type": kind, "agent_name": agent, "assigned_role": role,
        "budget_share": 8,
        "acceptance_criteria": [
            {"id": "AC1", "check": "file_exists", "target": "agents/%s.md" % agent},
            {"id": "AC2", "check": "file_exists",
             "target": "agents/tools/%s.tools.json" % agent}]}],
        "budget_total": budget, "budget_unit": unit}
    payload.update(extra)
    return payload


class TestTheLedgerIsRendered(unittest.TestCase):

    ROWS = [{"id": "C1", "owner": "cs-agent-designer", "state": "closed",
             "cycles": "2/3", "score": "100 (HARDENED)", "criteria": "2/2 passing",
             "verdict": "PASS_WITH_RISKS, score 80"}]

    def section(self):
        return mt.render_section(inventory(), self.ROWS, "Rendered from H1_x (sha256 abc).")

    def test_the_section_carries_the_inventory_as_approved(self):
        text = self.section()
        for fact in ("C1", "cs-agent-designer", "AC1, AC2", "20 dispatches",
                     "Rendered from H1_x", "PASS_WITH_RISKS, score 80", "2/3"):
            self.assertIn(fact, text)
        self.assertTrue(text.startswith(mt.BEGIN) and text.endswith(mt.END))

    def test_a_manifest_without_the_section_gets_it_appended(self):
        merged = mt.merge("# Manifest\n\nProse by the architect.\n", self.section())
        self.assertTrue(merged.startswith("# Manifest\n\nProse by the architect.\n"))
        self.assertIn(mt.BEGIN, merged)

    def test_a_hand_written_section_is_replaced_and_the_prose_kept(self):
        restated = ("# Manifest\nBefore.\n" + mt.BEGIN +
                    "\n| C2 | cs-prompt-engineer | loop_auditor >= 90 |\n" + mt.END +
                    "\nAfter, byte for byte.\n")
        merged = mt.merge(restated, self.section())
        self.assertNotIn("cs-prompt-engineer", merged)
        self.assertTrue(merged.startswith("# Manifest\nBefore.\n"))
        self.assertTrue(merged.endswith("\nAfter, byte for byte.\n"))

    def test_merging_twice_changes_nothing(self):
        once = mt.merge("# Manifest\n", self.section())
        self.assertEqual(mt.merge(once, self.section()), once)

    def test_a_begin_marker_without_its_end_loses_no_prose(self):
        broken = "# Manifest\n" + mt.BEGIN + "\nProse that must survive.\n"
        merged = mt.merge(broken, self.section())
        self.assertIn("Prose that must survive.", merged)
        self.assertEqual(merged.count(mt.BEGIN), 1)

    def test_cells_cannot_break_the_table(self):
        rows = [dict(self.ROWS[0], verdict="a | b\nc")]
        self.assertIn("a \\| b c", mt.render_section(inventory(), rows))

    def test_the_agent_is_named_or_read_from_its_criteria(self):
        self.assertEqual(mt.agent_of({"agent_name": "cs-a"}), "cs-a")
        self.assertEqual(mt.agent_of({"acceptance_criteria": [
            {"target": "agents/tools/cs-b.tools.json"}]}), "cs-b")
        self.assertIsNone(mt.agent_of({}))


class TestAssignmentsMustBeRoutable(unittest.TestCase):
    """DEV-8: the ledger reported the truth and the inventory did not."""

    ROUTING = {"H2": ["cs-agent-designer"], "H3": ["cs-prompt-engineer"]}

    def verify(self, payload, routing=ROUTING):
        return cv.verify("H1", payload, repo_root=REPO_ROOT, routing=routing)

    def test_the_live_assignment_is_rejected_and_the_right_owner_named(self):
        result = self.verify(inventory(role="cs-prompt-engineer"))
        self.assertFalse(result.passed)
        self.assertTrue(any("cs-prompt-engineer" in f and "cs-agent-designer" in f
                            for f in result.findings), result.findings)

    def test_a_routable_assignment_passes(self):
        result = self.verify(inventory())
        self.assertTrue(result.passed, result.findings)

    def test_a_type_the_workflow_cannot_build_is_rejected(self):
        for kind in ("skill", ""):
            self.assertFalse(self.verify(inventory(kind=kind)).passed, kind)

    def test_without_routing_assignments_are_not_judged(self):
        self.assertTrue(self.verify(inventory(role="anyone"), routing=None).passed)

    def test_the_engine_derives_routing_from_the_workflow(self):
        engine = bsp.BSPOrchestrator(load_dag(), hc.SimulatedHarnessAdapter())
        routing = engine._routing()
        self.assertEqual(routing["H2"], ["cs-agent-designer"])
        self.assertEqual(routing["H3"], ["cs-prompt-engineer"])


class TestTheBudgetIsMetered(unittest.TestCase):

    def verify(self, payload):
        return cv.verify("H1", payload, repo_root=REPO_ROOT)

    def test_the_live_unit_is_rejected(self):
        """20 tool calls: counted by nobody, so the budget could never fire."""
        result = self.verify(inventory(unit="tool_calls"))
        self.assertFalse(result.passed)
        self.assertTrue(any("dispatches" in f and "runtime budget" in f
                            for f in result.findings), result.findings)

    def test_a_budget_needs_a_unit_and_a_positive_total(self):
        self.assertFalse(self.verify(inventory(unit=None)).passed)
        self.assertFalse(self.verify(inventory(budget=0)).passed)

    def test_the_allocation_must_fit_the_total(self):
        over = inventory(budget=20, budget_allocation={"C1": 12, "C2": 12})
        self.assertFalse(self.verify(over).passed)
        within = inventory(budget=20, budget_allocation={"C1": 8, "C2": 8,
                                                         "reserve": 4})
        self.assertTrue(self.verify(within).passed)

    def test_staging_requires_the_unit(self):
        ok, errors = wr.ContractValidator.validate(
            "H1", {"components": inventory()["components"], "budget_total": 20})
        self.assertFalse(ok)
        self.assertTrue(any("budget_unit" in e for e in errors), errors)


class LedgerCase(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ledger-budget-")
        self.db = os.path.join(self.tmp, "state.db")
        self.persistence = wr.StatePersistenceEngine(db_path=self.db)
        self.dag = load_dag()

    def tearDown(self):
        self.persistence.close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def commit(self, task_id, ctype, payload, superstep):
        self.persistence.register_tasks(self.dag.name, superstep, [{"id": task_id}])
        ok, errors = self.persistence.stage_artifact(task_id, superstep, ctype, payload)
        assert ok, "fixture rejected by staging: %s" % errors
        self.persistence.commit_superstep(superstep, [task_id])

    def engine(self, adapter=None, **kwargs):
        kwargs.setdefault("approved", {"manifest-gate", "integrate"})
        kwargs.setdefault("repo_root", REPO_ROOT)
        return bsp.BSPOrchestrator(self.dag, adapter or hc.SimulatedHarnessAdapter(),
                                   persistence=self.persistence, **kwargs)

    @staticmethod
    def dispatched(adapter):
        return {t for batch in adapter.dispatched for t in batch["task_ids"]}


class TestTheEngagementBudgetStopsTheTeam(LedgerCase):

    def test_the_approved_budget_halts_the_run(self):
        self.commit("component-inventory", "H1", inventory(budget=3), 1)
        adapter = hc.SimulatedHarnessAdapter()
        report = self.engine(adapter, seed_completed={"discovery"}).run()

        self.assertEqual(report.exit_condition, bsp.EXIT_BUDGET, report.reason)
        self.assertIn("engagement budget of 3 dispatches", report.reason)
        self.assertGreaterEqual(self.persistence.engagement_dispatches(self.dag.name), 3)
        self.assertNotIn("integrate", self.dispatched(adapter))

    def test_the_budget_is_counted_across_runs(self):
        """A per-run counter would let three runs spend three budgets."""
        self.commit("component-inventory", "H1", inventory(budget=4), 1)
        first = self.engine(seed_completed={"discovery"}, max_dispatches=2).run()
        self.assertIn("dispatch budget of 2", first.reason)
        second = self.engine(seed_completed={"discovery"}).run()
        self.assertEqual(second.exit_condition, bsp.EXIT_BUDGET, second.reason)
        self.assertIn("engagement budget of 4 dispatches", second.reason)
        self.assertEqual(self.persistence.engagement_dispatches(self.dag.name), 4)

    def test_a_budget_in_an_unmetered_unit_is_not_enforced_silently(self):
        """It cannot pass the H1 gate, so it never reaches the engine as approved."""
        result = cv.verify("H1", inventory(unit="tool_calls"), repo_root=REPO_ROOT)
        self.assertFalse(result.passed)


class TestContractlessWorkIsNotRedone(LedgerCase):

    def test_a_finished_discovery_is_not_dispatched_again(self):
        first = hc.SimulatedHarnessAdapter()
        self.engine(first, max_dispatches=1).run()
        self.assertIn("discovery", self.dispatched(first))

        second = hc.SimulatedHarnessAdapter()
        self.engine(second, max_dispatches=1).run()
        self.assertNotIn("discovery", self.dispatched(second),
                         "a read-only step that already finished was paid for twice")

    def test_a_pure_gate_is_still_checked_again(self):
        """Excluded on purpose: that is how an approval lapses between runs."""
        self.commit("component-inventory", "H1", inventory(), 1)
        wr.decide_gate(self.dag, "manifest-gate", "APPROVED", "demo-approver",
                       rationale="first inventory", db_path=self.db,
                       persistence=self.persistence)
        source = wr.ApprovalSource(self.db, self.persistence)
        self.engine(approved=None, approval_source=source,
                    seed_completed={"discovery"}, max_supersteps=1).run()
        self.assertEqual(self.persistence.get_task_states(self.dag.name).get(
            "manifest-gate"), "SUCCEEDED")

        self.commit("component-inventory", "H1", inventory(budget=40), 7)
        report = self.engine(approved=None, approval_source=source,
                             seed_completed={"discovery"}).run()
        self.assertIn("manifest-gate", report.awaiting_approval)


class _ShipsFiles(hc.SimulatedHarnessAdapter):
    """An integrator with a real workspace, writing the files it is given."""

    TARGET = "ecosystems/_local/demo/"

    def __init__(self, workspace, files, **kwargs):
        hc.SimulatedHarnessAdapter.__init__(self, **kwargs)
        self._workspace = workspace
        self._files = files

    def worker_workspace(self, task_id):
        return self._workspace if task_id == "integrate" else None

    def collect_contract_envelope(self, task_id):
        envelope = hc.SimulatedHarnessAdapter.collect_contract_envelope(self, task_id)
        if task_id != "integrate":
            return envelope
        for rel, text in self._files.items():
            path = os.path.join(self._workspace, rel)
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
        payload = dict(envelope["payload"], target_path=self.TARGET,
                       files_written=sorted(self._files))
        return hc.build_envelope(task_id, "H7", payload,
                                 producer=self.workers[task_id]["agent_name"])


class TestTheEngineWritesTheLedgerItVerified(LedgerCase):

    SPEC = hc.HARDENED_SPEC_MARKDOWN % AGENT
    RESTATED = ("# MANIFEST - demo\n\nWhy this ecosystem exists.\n\n" + mt.BEGIN +
                "\n| C1 | cs-prompt-engineer | loop_auditor >= 90 |\n" + mt.END +
                "\n\nRisks, in the architect's words.\n")

    def run_integration(self, **inventory_extra):
        self.commit("component-inventory", "H1", inventory(**inventory_extra), 1)
        self.commit("design-agents", "H2", {
            "agent_name": AGENT, "spec_markdown": self.SPEC,
            "tool_schema": {"name": "noop"}, "exit_conditions": dict(EXITS)}, 2)
        self.commit("engineer-prompts", "H3", {
            "agent_name": AGENT, "system_prompt": "p",
            "eval_set": [{"input": "i", "expected": "o"}],
            "baseline_scores": {"relevance": 0.9, "faithfulness": 0.9}}, 3)
        self.commit("security-audit", "H4", {
            "target_component": AGENT, "verdict": "PASS", "score": 100,
            "findings": [], "remediation_hints": []}, 4)
        repo = os.path.join(self.tmp, "repo")
        rubric = os.path.join(repo, cv.LOOP_AUDITOR)
        os.makedirs(os.path.dirname(rubric))
        shutil.copyfile(os.path.join(REPO_ROOT, cv.LOOP_AUDITOR), rubric)
        adapter = _ShipsFiles(os.path.join(self.tmp, "workspace"), {
            _ShipsFiles.TARGET + "agents/%s.md" % AGENT: self.SPEC,
            _ShipsFiles.TARGET + "MANIFEST.md": self.RESTATED})
        self.adapter = adapter
        report = self.engine(adapter, seed_completed={"discovery"},
                             repo_root=repo, max_attempts=1).run()
        with open(os.path.join(repo, _ShipsFiles.TARGET, "MANIFEST.md"),
                  encoding="utf-8") as fh:
            return report, fh.read()

    def test_the_promoted_manifest_carries_the_rendered_ledger(self):
        report, manifest = self.run_integration()
        self.assertEqual(report.exit_condition, bsp.EXIT_SUCCESS, report.reason)
        self.assertNotIn("cs-prompt-engineer", manifest,
                         "the hand-written restatement must not survive")
        for fact in ("| C1 | agent | %s | cs-agent-designer | AC1, AC2 | 8 |" % AGENT,
                     "20 dispatches", "Rendered from H1_component-inventory_1",
                     "closed", "100 (HARDENED)", "2/2 passing", "PASS, score 100"):
            self.assertIn(fact, manifest)
        self.assertTrue(manifest.startswith("# MANIFEST - demo\n\nWhy this ecosystem"))
        self.assertIn("Risks, in the architect's words.", manifest)

    def test_the_gate_checked_the_manifest_that_was_promoted(self):
        """Engagement criteria see the rendered tables, not the worker's copy."""
        report, _ = self.run_integration(engagement_acceptance_criteria=[
            {"id": "AE1", "check": "text_contains", "target": "MANIFEST.md",
             "text": "Shared Iteration Ledger"},
            {"id": "AE2", "check": "regex_absent", "target": "MANIFEST.md",
             "pattern": "cs-prompt-engineer"}])
        self.assertEqual(report.exit_condition, bsp.EXIT_SUCCESS, report.reason)

    def test_a_first_attempt_acceptance_counts_as_a_cycle(self):
        """W4 live: "0/3" next to a PASS_WITH_RISKS verdict in the same row."""
        report, manifest = self.run_integration()
        self.assertEqual(report.exit_condition, bsp.EXIT_SUCCESS, report.reason)
        self.assertIn("| C1 | cs-agent-designer | closed | 1/1 |", manifest)

    def test_the_integrator_is_shown_the_criteria_it_is_judged_by(self):
        """W4 live: it met ENG-1 only because its own spec listed the same paths."""
        criteria = [{"id": "AE1", "check": "text_contains", "target": "MANIFEST.md",
                     "text": "Shared Iteration Ledger"}]
        report, _ = self.run_integration(engagement_acceptance_criteria=criteria)
        self.assertEqual(report.exit_condition, bsp.EXIT_SUCCESS, report.reason)
        attached = self.adapter.workers["integrate"]["step"]["_engagement_criteria"]
        self.assertEqual(attached["criteria"], criteria)
        self.assertEqual(attached["inventory"], "H1_component-inventory_1")
        self.assertNotIn("_engagement_criteria",
                         self.adapter.workers["team-retro-check"]["step"],
                         "only the step that owes the integration record is judged by them")
        self.assertNotIn("H1_Component_Inventory", self.dag.steps["integrate"]["inputs"],
                         "as an input, a rejected integration would reopen the inventory")


class TestTheLedgerCountsOnlyWhatHappened(LedgerCase):

    def test_a_component_not_yet_produced_has_used_no_cycle(self):
        self.commit("component-inventory", "H1", inventory(), 1)
        rows = self.engine(max_attempts=3)._ledger_rows(inventory())
        self.assertEqual(rows[0]["cycles"], "0/3")


class TestTheWorkersAreToldTheTruth(unittest.TestCase):

    notes = staticmethod(cca.ClaudeCodeHarnessAdapter._schema_notes)

    def test_the_inventory_author_learns_the_budget_and_routing_rules(self):
        note = self.notes("H1")
        self.assertIn("dispatches", note)
        self.assertIn("ENGAGEMENT budget", note)
        self.assertIn("runtime", note)
        self.assertIn("assigned_role", note)

    def test_the_integrator_is_told_the_ledger_is_generated(self):
        note = self.notes("H7")
        self.assertIn("GENERATED", note)
        self.assertIn("do not write the inventory", note)

    def test_the_integrator_prompt_lists_the_engagement_criteria(self):
        adapter = cca.ClaudeCodeHarnessAdapter(repo_root=REPO_ROOT)
        task = {"id": "integrate", "outputs": ["H7_Integration_Record"],
                "_engagement_criteria": {
                    "inventory": "H1_component-inventory_1", "sha256": "b" * 64,
                    "criteria": [{"id": "ENG-1", "check": "paths_within",
                                  "allowed": ["agents/", "exports/", "MANIFEST.md"]}]}}
        prompt = adapter._build_prompt(task)
        block = prompt[prompt.index("<engagement_criteria"):]
        for fact in ("H1_component-inventory_1", "ENG-1", "paths_within", "exports/"):
            self.assertIn(fact, block)
        self.assertTrue(all(ord(ch) < 128 for ch in block), "non-ASCII in the block")
        self.assertNotIn("<engagement_criteria",
                         adapter._build_prompt({"id": "integrate"}))

    def test_the_architect_spec_no_longer_claims_to_write_the_ledger(self):
        for path in ("agents/cs-agentic-system-architect.md",
                     ".claude/agents/cs-agentic-system-architect.md",
                     "agents/CLAUDE.md"):
            with open(os.path.join(REPO_ROOT, path), encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotIn("only writer** of the Shared Iteration Ledger", text, path)
            self.assertNotIn("only writer of the ledger", text, path)
            self.assertIn("restate", text, path)


if __name__ == "__main__":
    unittest.main(verbosity=2)
