#!/usr/bin/env python3
"""Bulk Synchronous Parallel orchestrator: the closed superstep loop.

Implements section 3 of documentation/delivery/fase-2-orquestacion-logica-central.md
against the seven-primitive contract in harness_contract.py.

Why it exists. The specification describes a BSP engine: resolve the topological
frontier, fan out under isolation, block on a synchronization barrier, ingest the
returned contracts, reduce them into state, commit atomically, repeat. What existed
was the first step only. `workflow_runner.main()` computed one frontier and printed
a dispatch plan; there was no loop, no barrier, and no fan-in. Workers wrote
result.json files that nothing read, so `staged_artifacts` stayed empty and
`commit_superstep` never fired on a real run.

This module closes that cycle. It is deliberately harness-agnostic: it drives an
IHarnessAdapter and never imports a provider. Swapping SimulatedHarnessAdapter for
the production one changes where work runs, not how the graph is governed.

Every loop here declares its exit conditions from the canonical six-type taxonomy.
An orchestrator without brakes is the specific thing this repository refuses to
ship, and an engine is the worst place to make an exception.

Python 3.8+ standard library only.
"""

import hashlib
import json
import os
import shutil
import time
from typing import Any, Dict, List, Optional, Set, Tuple

import audit_feedback
import contract_verifier
import harness_contract as hc
import manifest_tables


# ---------------------------------------------------------------------------
# EXIT CONDITIONS
# ---------------------------------------------------------------------------

#: Canonical taxonomy. Every run terminates through exactly one of these, and the
#: report names which - "it finished" is not an acceptable answer from an engine
#: that can spend money and mutate a repository.
EXIT_MAX_ITERATIONS = "max_iterations"
EXIT_NO_PROGRESS = "no_progress"
EXIT_OSCILLATION = "oscillation"
EXIT_BUDGET = "budget"
EXIT_SUCCESS = "success_predicate"
EXIT_ESCALATION = "escalation_trigger"

#: What a remediation attempt concluded. A reopened task is NOT a failed one: it
#: is queued to run again, and reporting it as failed put the same task in both
#: `completed` and `failed` on a run that succeeded.
OUTCOME_ACCEPTED = "accepted"
OUTCOME_REOPENED = "reopened"
OUTCOME_FAILED = "failed"
#: The step declined to act, and a human now decides. Not a failure to record
#: over: the ledger already says ESCALATED, with the reason.
OUTCOME_ESCALATED = "escalated"


class RunReport(object):
    """Outcome of one orchestration run."""

    def __init__(self):
        self.exit_condition = None
        self.reason = ""
        self.supersteps = 0
        self.completed: List[str] = []
        self.staged: List[str] = []
        self.failed: List[str] = []
        self.awaiting_approval: List[str] = []
        self.dispatch_count = 0
        self.elapsed_seconds = 0.0
        #: Set when the harness itself refused to run, as opposed to a task failing.
        self.harness_error = ""
        #: task_id -> findings, for contracts that staged but failed acceptance.
        self.rejected: Dict[str, List[str]] = {}
        #: Contracts whose remediation loop ended without converging. Each entry
        #: names the task, the exit condition that fired and the reason, because
        #: "it failed" and "it failed three times and needs you" are different
        #: messages to the person reading this report.
        self.escalations: List[Dict[str, Any]] = []
        self.events: List[Dict[str, Any]] = []

    @property
    def succeeded(self) -> bool:
        return self.exit_condition == EXIT_SUCCESS

    def as_dict(self) -> Dict[str, Any]:
        # A task that ended up completed is not a failure of the run, whatever
        # happened on the way. Without this the same id appeared in `completed`
        # and `failed` on a run that reported success - and the H5 handoff, whose
        # acceptance criterion is an empty deviations list, is built from here.
        done = set(self.completed)
        failed = sorted(set(self.failed) - done)
        rejected = {k: v for k, v in self.rejected.items() if k not in done}
        return {
            "exit_condition": self.exit_condition,
            "reason": self.reason,
            "succeeded": self.succeeded,
            "supersteps": self.supersteps,
            "completed": sorted(self.completed),
            "staged": sorted(self.staged),
            "failed": failed,
            "awaiting_approval": sorted(self.awaiting_approval),
            "harness_error": self.harness_error,
            "rejected": rejected,
            "escalations": self.escalations,
            "dispatch_count": self.dispatch_count,
            "elapsed_seconds": round(self.elapsed_seconds, 3),
        }


# ---------------------------------------------------------------------------
# ORCHESTRATOR
# ---------------------------------------------------------------------------

class BSPOrchestrator(object):
    """Drives a workflow DAG to completion over any Harness X.

    The engine owns graph governance - what may run, when, and whether the result
    is admissible. The adapter owns execution. Keeping that boundary is what makes
    the same conformance suite meaningful for a simulated and a production harness.
    """

    def __init__(self,
                 dag,
                 adapter: hc.IHarnessAdapter,
                 persistence=None,
                 approved: Optional[Set[str]] = None,
                 approval_source=None,
                 rejections: Optional[Dict[str, Dict[str, Any]]] = None,
                 seed_completed: Optional[Set[str]] = None,
                 max_supersteps: int = 20,
                 max_dispatches: int = 200,
                 wall_clock_seconds: float = 3600.0,
                 barrier_timeout_seconds: float = 900.0,
                 no_progress_limit: int = 2,
                 verify_acceptance: bool = True,
                 repo_root: str = ".",
                 max_attempts: int = audit_feedback.DEFAULT_MAX_ATTEMPTS):
        self.dag = dag
        self.adapter = adapter
        self.persistence = persistence
        #: Task ids carrying a valid human approval. The engine never derives this
        #: itself: approval is a fact recorded elsewhere, not a judgement the
        #: orchestrator is entitled to make.
        self.approved = set(approved or ())
        #: Where approvals are read at dispatch time, as decision records. When
        #: given it governs, and `approved` is ignored: a set handed in before the
        #: run is a snapshot, and an approval can stop covering its content DURING
        #: a run - an audit that reopens producers commits new contracts under an
        #: approval given over the old ones. Spec 6.2 checks at dispatch time.
        #: The engine still judges nothing. The source says whether a recorded
        #: decision covers what the step shows now.
        self.approval_source = approval_source
        #: gate id -> the decision record currently authorising it.
        self._approval_records: Dict[str, Dict[str, Any]] = {}
        #: Empty when a source governs: the snapshot is ignored then, and
        #: seeding from it would report every id the source does not confirm
        #: as a lapsed approval on the first refresh.
        self._approved_now: Set[str] = (set() if approval_source is not None
                                        else set(self.approved))
        #: Gates approved earlier in this run whose approval stopped covering
        #: their content, so the halt can say why a signed gate is waiting again.
        self._lapsed: Set[str] = set()
        #: integrate task -> the MANIFEST.md text the gate verified, with the
        #: generated inventory and ledger in it; promotion writes exactly this.
        self._generated_manifests: Dict[str, str] = {}
        #: gate id -> the recorded rejection. Like `approved`, this is a fact
        #: recorded elsewhere, never a judgement the orchestrator makes.
        self.rejections = dict(rejections or {})
        #: Steps treated as already done at start-up, on top of whatever the ledger
        #: records. Lets an operator resume mid-graph, or exercise one step without
        #: re-running its predecessors.
        self.seed_completed = set(seed_completed or ())

        # --- exit conditions, all six, declared before the loop can start ----
        self.max_supersteps = max_supersteps          # max_iterations
        self.no_progress_limit = no_progress_limit    # no_progress
        self.max_dispatches = max_dispatches          # budget (work units)
        self.wall_clock_seconds = wall_clock_seconds  # budget (time)
        self.barrier_timeout_seconds = barrier_timeout_seconds

        #: Run the declared acceptance criteria before promoting a contract.
        #: Off only for tests that deliberately exercise the staging path alone.
        self.verify_acceptance = verify_acceptance
        self.repo_root = repo_root

        #: Audit cycles a contract may consume before the human decides. 1 turns
        #: remediation off entirely: the first rejection escalates, which is the
        #: behaviour every run had before the loop was wired.
        self.max_attempts = max_attempts
        #: The controller needs somewhere to count attempts. Without a ledger it
        #: counts in memory rather than not at all - an attempt cap that cannot
        #: observe previous attempts does not cap anything.
        self.feedback = audit_feedback.AuditFeedbackController(
            self.persistence if self.persistence is not None
            else audit_feedback.InMemoryFeedbackLog(),
            max_attempts=max_attempts)

        #: task_id -> defect report to attach on its next dispatch. Set when an
        #: audit sends work back to whoever produced it; consumed when that task
        #: is next prepared, so the marker never outlives the retry it belongs to.
        self._pending_remediation: Dict[str, Dict[str, Any]] = {}
        #: Set when a superstep reopened producers. Such a superstep closes no
        #: task, but it did move the state machine - without this the
        #: `no_progress` counter reads a team-scale remediation cycle as a
        #: stall and halts the very loop it was meant to protect.
        self._reopened_this_superstep = False
        #: Bumped whenever an audit reopens producers. See _frontier_signature.
        self._generation = 0

        self._frontier_history: List[str] = []

    def _producers_of(self, targets) -> List[str]:
        """Task ids an H4's findings point back at.

        A target is either a contract type ("H2"), resolved against the steps'
        declared `outputs`, or a component name ("cs-pr-reviewer"), resolved by
        looking through the committed payloads for whoever produced it.

        Both, because a live run showed the auditor names the component - which
        is what the prompt asks of it - while this resolved only contract types.
        Nothing matched, so the loop remediated the auditor rather than reopening
        the producers whose work had been rejected.
        """
        # A target arrives either as a bare type from a finding ("H2") or as the
        # full output name from a step's `inputs` ("H2_Agent_Spec_Package").
        # Comparing the long form against the step's own `split("_")[0]` matched
        # nothing, so a rejection reopened no one. Only contract-type targets are
        # shortened; a component name keeps its underscores.
        def _norm(target):
            text = str(target)
            return (text.split("_")[0].upper()
                    if self._CONTRACT_INPUT.match(text) else text.upper())

        wanted = {_norm(t) for t in targets}
        producers = []
        for step_id, step in self.dag.steps.items():
            for output in step.get("outputs") or []:
                if str(output).split("_")[0].upper() in wanted:
                    producers.append(step_id)
                    break

        unresolved = {t for t in targets
                      if not contract_verifier._TARGET_RE.match(str(t).upper())}
        if unresolved and self.persistence is not None:
            try:
                committed = self.persistence.get_committed_contracts()
            except Exception:
                committed = []
            for contract in committed:
                producer = contract.get("producer_task")
                if not producer or producer in producers:
                    continue
                blob = json.dumps(contract.get("payload", {}),
                                  ensure_ascii=True).lower()
                if any(str(name).lower() in blob for name in unresolved):
                    producers.append(producer)
        return producers

    # -- helpers ------------------------------------------------------------

    def _completed_from_state(self) -> Set[str]:
        """What the ledger says is already done, so a resumed run starts past it.

        A step that owes no contract finishes with a ledger state and nothing
        else. `get_completed_tasks` joins on committed contracts, so such a step
        was re-dispatched on every run: an earlier fix wrote its SUCCEEDED state
        and nothing read it back. On a live engagement every resume paid an
        agent to repeat a read-only discovery.

        Pure gates are excluded on purpose. They are re-checked on every run,
        and that is what lets an approval lapse when the content it covered has
        changed since.
        """
        if self.persistence is None:
            return set()
        try:
            done = set(self.persistence.get_completed_tasks(self.dag.name))
        except Exception:
            return set()
        try:
            states = self.persistence.get_task_states(self.dag.name)
        except Exception:
            states = {}
        for sid, step in self.dag.steps.items():
            if (states.get(sid) == "SUCCEEDED" and not step.get("outputs")
                    and not self._is_pure_gate(step)):
                done.add(sid)
        return done

    def _record_dispatches(self, report: RunReport, task_ids: List[str]) -> None:
        """Count dispatches in the ledger, where an engagement budget reads them."""
        if self.persistence is None or not task_ids:
            return
        try:
            self.persistence.record_dispatches(task_ids)
        except Exception as exc:
            self._emit(report, "EVT_ERROR",
                       {"phase": "record_dispatches", "error": str(exc)})

    def _routing(self) -> Dict[str, List[str]]:
        """contract type -> the agents of the steps that produce it.

        What an inventory's assignments are checked against: a component
        assigned to a role the workflow never routes its contract to cannot be
        built by that role.
        """
        routes = {}
        for step in self.dag.steps.values():
            for output in step.get("outputs") or []:
                routes.setdefault(str(output).split("_")[0].upper(),
                                  set()).add(step.get("agent"))
        return {k: sorted(a for a in v if a) for k, v in routes.items()}

    def _engagement_budget_spent(self) -> Optional[str]:
        """Why the approved inventory's budget stops the team, or None.

        Metered across every run of the engagement. The live inventory declared
        20 tool calls, a unit the engine cannot count, and nothing ever fired.
        """
        if self.persistence is None:
            return None
        inventory, problem = self._approved_inventory()
        if problem or not inventory or inventory.get("budget_unit") != "dispatches":
            return None
        total = inventory.get("budget_total")
        if isinstance(total, bool) or not isinstance(total, (int, float)):
            return None
        try:
            used = self.persistence.engagement_dispatches(self.dag.name)
        except Exception:
            return None
        if used >= total:
            return ("the engagement budget of %s dispatches declared by the "
                    "approved inventory is spent: %d used across this "
                    "engagement's runs" % (total, used))
        return None

    @staticmethod
    def _frontier_signature(steps: List[Dict[str, Any]],
                            generation: int = 0) -> str:
        """Identify a frontier for the oscillation guard.

        The generation counter is part of the identity. Each time an audit sends
        work back, the graph enters a new generation: the same task ids are
        about to run over different artifacts, which is the remediation cycle
        working, not the graph going in circles. Hashing ids alone aborted that
        cycle as oscillation on its first turn. Within one generation a genuine
        loop still trips the guard, and the audit attempt cap bounds the number
        of generations, so this cannot become an unbounded loop.
        """
        ids = sorted(s.get("id", "?") for s in steps)
        return hashlib.sha256(
            json.dumps([ids, generation]).encode("utf-8")).hexdigest()

    def _emit(self, report: RunReport, event: str, data: Dict[str, Any]) -> None:
        try:
            self.adapter.stream_ipc_events(event, data)
        except Exception:
            pass  # telemetry must never take down an orchestration
        report.events.append({"event": event, "data": data})

    @staticmethod
    def _is_pure_gate(step: Dict[str, Any]) -> bool:
        """A gate node carries no work; approving it IS completing it.

        A self-gated action (type action + requires_approval) is the opposite: the
        work still has to run, and resolving it as complete would skip the
        irreversible step it guards while reporting success.
        """
        return step.get("type") == "gate"

    # -- human decisions ----------------------------------------------------

    def _refresh_approvals(self, report: RunReport) -> Set[str]:
        """Re-read which gates carry an approval covering what they show now.

        Called before every frontier. Without a source this is the snapshot the
        engine was given, unchanged.
        """
        if self.approval_source is None:
            self._approved_now = set(self.approved)
            return self._approved_now
        approved, records = set(), {}
        for sid, step in self.dag.steps.items():
            if not step.get("requires_approval"):
                continue
            try:
                record = self.approval_source.valid_record(step)
            except Exception as exc:
                # Fail closed: an approval that cannot be read is not one.
                self._emit(report, "EVT_ERROR",
                           {"phase": "approval_check", "task_id": sid,
                            "error": str(exc)})
                record = None
            if record:
                approved.add(sid)
                records[sid] = record
        for sid in sorted(self._approved_now - approved):
            self._lapsed.add(sid)
            self._emit(report, "EVT_APPROVAL_LAPSED",
                       {"task_id": sid,
                        "reason": "the approval no longer covers the contracts "
                                  "this gate reviews"})
        self._approved_now = approved
        self._approval_records = records
        return approved

    def _attach_gate_decisions(self, report: RunReport,
                               step: Dict[str, Any]) -> Dict[str, Any]:
        """Hand a step the human decisions that authorise it.

        Approval reached a worker as a bare marker, `_approved`, and nothing more,
        so the rationale and the accepted risks stayed in the ledger. On the full
        live run `integrate` could not see that its open risks had been accepted.
        It correctly declined, and a remediation loop then pushed it through,
        reading the refusal as a defect. The decision is the evidence, and the
        step now receives it.

        A step receives its own approval when it is self-gated, and the approval
        of any pure gate it depends on directly - the gate that authorised it.
        """
        gate_ids = []
        if step.get("requires_approval"):
            gate_ids.append(step.get("id"))
        for dep in step.get("depends_on") or []:
            if self._is_pure_gate(self.dag.steps.get(dep) or {}):
                gate_ids.append(dep)
        decisions = [self._approval_records[g] for g in gate_ids
                     if g in self._approval_records]
        if not decisions:
            return step
        entry = dict(step)
        entry["_gate_decisions"] = decisions
        self._emit(report, "EVT_GATE_DECISIONS_ATTACHED",
                   {"task_id": step.get("id"),
                    "gates": [d.get("gate") for d in decisions]})
        return entry

    def _attach_engagement_criteria(self, report: RunReport,
                                    step: Dict[str, Any]) -> Dict[str, Any]:
        """Hand the integrator the engagement criteria its record is judged by.

        The H7 gate runs the approved inventory's engagement criteria on what
        ships. `integrate` does not take the inventory as an input, so that
        rejecting it cannot reopen the inventory, and it was told only that such
        criteria exist. On the W4 live run it met them because its own spec
        happened to list the same directories.
        """
        if not any(str(o).split("_")[0].upper() == "H7"
                   for o in step.get("outputs") or []):
            return step
        contract, _ = self._approved_inventory_contract()
        criteria = ((contract or {}).get("payload") or {}).get(
            "engagement_acceptance_criteria") or []
        if not criteria:
            return step
        entry = dict(step)
        entry["_engagement_criteria"] = {"inventory": contract.get("contract_id"),
                                         "sha256": contract.get("sha256") or "",
                                         "criteria": criteria}
        self._emit(report, "EVT_ENGAGEMENT_CRITERIA_ATTACHED",
                   {"task_id": step.get("id"),
                    "criteria": [c.get("id") for c in criteria
                                 if isinstance(c, dict)]})
        return entry

    def _carrying_previous(self, defect_report: Dict[str, Any],
                           producer: str) -> Dict[str, Any]:
        """A copy of the defect report that carries what the producer last made.

        A remediation mandate named the defects and nothing else, so the worker
        had to find its previous artifact itself. That worked only while it
        re-entered the same worktree. Once stale worktrees were retired, the
        Phase 4 architect was told by a human to "change nothing else" and had
        nothing to change: it regenerated the inventory. Only 12 of 29 criteria
        survived unchanged, and four the human never mentioned changed or
        disappeared.
        """
        dispatched = dict(defect_report)
        contracts = []
        if self.persistence is not None:
            try:
                contracts = [c for c in self.persistence.get_committed_contracts()
                             if c.get("producer_task") == producer]
            except Exception:
                contracts = []
        dispatched["previous_contracts"] = [
            {"contract_type": c.get("contract_type"),
             "contract_id": c.get("contract_id"), "payload": c.get("payload")}
            for c in contracts]
        return dispatched

    def _escalate(self, report: RunReport, task_id: str, kind: str,
                  reason: str, findings) -> None:
        """Stop, and hand a decision the worker cannot make to a human.

        Never remediated. A remediation mandate tells a worker its output was
        rejected and to "patch only what the defects below name". Two cases
        are not the worker's to patch:

          - "refusal": the worker declined an irreversible action. The mandate
            reads as an order to perform it; on the full live run it was read
            exactly that way.
          - "unjudged": no approved inventory covers what the work is judged
            against. The producer cannot repair a governance gap, and three
            remediation cycles would only spend three agents discovering that.
        """
        report.escalations.append({
            "task_id": task_id,
            "kind": kind,
            "exit_condition": EXIT_ESCALATION,
            "attempt": None,
            "reason": reason,
            "findings": list(findings),
        })
        report.rejected[task_id] = list(findings)
        self._emit(report, "EVT_REFUSAL_ESCALATED" if kind == "refusal"
                   else "EVT_UNJUDGED_ESCALATED",
                   {"task_id": task_id, "reason": reason})
        if self.persistence is not None:
            try:
                self.persistence.mark_task_state(task_id, "ESCALATED",
                                                 error_summary=reason)
            except Exception as exc:
                self._emit(report, "EVT_ERROR",
                           {"phase": "mark_task_state", "task_id": task_id,
                            "error": str(exc)})

    @staticmethod
    def _escalation_reason(escalation: Dict[str, Any]) -> str:
        if escalation.get("kind") == "refusal":
            return ("%s declined to proceed: %s. A refusal is recorded as a "
                    "decision and is not sent back for remediation; a human "
                    "decides." % (escalation["task_id"], escalation["reason"]))
        if escalation.get("kind") == "unjudged":
            return ("%s cannot be judged: %s. It is held for a human rather than "
                    "sent back, because the producer cannot fix what its work is "
                    "judged against." % (escalation["task_id"], escalation["reason"]))
        return ("remediation escalated on %s after attempt %s (%s): %s"
                % (escalation["task_id"], escalation["attempt"],
                   escalation["exit_condition"], escalation["reason"]))

    # -- what a contract is judged against ----------------------------------

    def _approved_inventory(self) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
        """(the approved inventory's payload, or why there is none)."""
        contract, problem = self._approved_inventory_contract()
        return (contract["payload"] if contract else None), problem

    def _approved_inventory_contract(self) -> Tuple[Optional[Dict[str, Any]],
                                                    Optional[str]]:
        """(the inventory to judge a contract against, or why there is none).

        The approved one, by checksum. The acceptance gate used to receive only
        the contract under judgement, so it fell back on a bar written into the
        code, and the components of the full live run closed green while
        failing ten of the fourteen criteria a human had approved (DEV-7).

        When approvals are read from a source, the current inventory must be the
        one a valid approval binds. Reopening the inventory's producer during a
        run leaves the gate above it completed, and the steps after it would
        otherwise be judged against criteria nobody approved. Without a source
        (a snapshot of approvals) the current inventory is used as it stands.
        """
        if self.persistence is None:
            return None, None
        try:
            inventories = self.persistence.get_committed_contracts(["H1"])
        except Exception as exc:
            return None, "the approved inventory could not be read: %s" % exc
        gates = [sid for sid, step in self.dag.steps.items()
                 if step.get("requires_approval")
                 and any(str(i).split("_")[0].upper() == "H1"
                         for i in step.get("inputs") or [])]
        if self.approval_source is None or not gates:
            return (inventories[-1] if inventories else None), None
        for gate in gates:
            record = self._approval_records.get(gate) or {}
            for bound in record.get("reviewed_contracts") or []:
                if str(bound.get("contract_type", "")).split("_")[0].upper() != "H1":
                    continue
                for inventory in inventories:
                    if (inventory.get("contract_id") == bound.get("contract_id")
                            and (inventory.get("sha256") or "")
                            == (bound.get("sha256") or "")):
                        return inventory, None
        current = inventories[-1]["contract_id"] if inventories else "none"
        return None, ("no valid approval at %s covers the current inventory (%s); "
                      "judging this contract against it would apply criteria "
                      "nobody approved" % (", ".join(gates), current))

    def _audited_tree(self) -> Dict[str, str]:
        """Every file the current agent specifications materialise."""
        if self.persistence is None:
            return {}
        try:
            specs = self.persistence.get_committed_contracts(["H2"])
        except Exception:
            return {}
        tree = {}
        for contract in specs:
            tree.update(contract_verifier.materialise(
                "H2", contract.get("payload") or {}))
        return tree

    def _shipped_tree(self, task_id: str,
                      payload: Dict[str, Any]) -> Optional[Dict[str, Optional[str]]]:
        """What the worker actually wrote, by ecosystem path.

        None when the worker has no filesystem: nothing is promoted from it
        then, so there is nothing shipped to read. Resolved the way
        `_promote_files` resolves the same paths, so the gate reads exactly the
        bytes that promotion then copies.
        """
        try:
            workspace = self.adapter.worker_workspace(task_id)
        except Exception:
            workspace = None
        if not workspace or not os.path.isdir(workspace):
            return None
        target = str(payload.get("target_path") or "").strip().rstrip("/")
        tree = {}
        for rel in payload.get("files_written") or []:
            rel = str(rel).replace("\\", "/").lstrip("/")
            if not target or not rel.startswith(target + "/"):
                continue
            key = rel[len(target) + 1:]
            try:
                with open(os.path.join(workspace, rel), encoding="utf-8",
                          errors="replace") as fh:
                    tree[key] = fh.read()
            except OSError:
                tree[key] = None
        return tree

    def _verification_kwargs(self, task_id: str,
                             envelope: Dict[str, Any]) -> Dict[str, Any]:
        """What the acceptance gate needs beyond the contract it judges."""
        ctype = str(envelope.get("contract_type", "")).split("_")[0].upper()
        if ctype == "H1":
            # Assignments are checked against what this workflow can route.
            return {"routing": self._routing()}
        if ctype not in ("H2", "H7"):
            return {}
        contract, problem = self._approved_inventory_contract()
        inventory = contract["payload"] if contract else None
        kwargs = {"inventory": inventory, "inventory_problem": problem}
        if ctype == "H7":
            kwargs["audited"] = self._audited_tree()
            shipped = self._shipped_tree(task_id, envelope.get("payload") or {})
            if (shipped is not None and contract is not None
                    and shipped.get("MANIFEST.md") is not None):
                # The inventory and the ledger are rendered, never restated. The
                # gate checks the manifest with them in it, and promotion then
                # writes exactly the text that was checked.
                merged = manifest_tables.merge(shipped["MANIFEST.md"],
                                               self._ledger_section(contract))
                shipped["MANIFEST.md"] = merged
                self._generated_manifests[task_id] = merged
            kwargs["shipped"] = shipped
        return kwargs

    # -- the rendered ledger --------------------------------------------------

    @staticmethod
    def _ledger_state(state: Optional[str], results: List[Dict[str, Any]],
                      history: List[Dict[str, Any]]) -> str:
        if state == "SUCCEEDED":
            return ("closed" if all(r["passed"] for r in results)
                    else "open: criteria failing")
        if state in ("ESCALATED", "FAILED"):
            return state.lower()
        if any(h.get("verdict") == "FAIL" for h in history):
            return "remediation"
        return "draft" if state else "not started"

    def _ledger_rows(self, inventory: Dict[str, Any]) -> List[Dict[str, Any]]:
        """One row per component, every value read from the ledger or computed."""
        producers = {}
        for sid, step in self.dag.steps.items():
            for output in step.get("outputs") or []:
                producers.setdefault(str(output).split("_")[0].upper(), []).append(sid)
        try:
            states = self.persistence.get_task_states(self.dag.name)
        except Exception:
            states = {}
        tree = self._audited_tree()
        try:
            audits = self.persistence.get_committed_contracts(["H4"])
        except Exception:
            audits = []
        verdict = ("%s, score %s" % (audits[-1]["payload"].get("verdict"),
                                     audits[-1]["payload"].get("score"))
                   if audits else "no audit yet")
        results = contract_verifier.component_criteria_results(
            inventory, tree, self.repo_root)

        rows = []
        for index, component in enumerate(inventory.get("components") or [], 1):
            if not isinstance(component, dict):
                continue
            label = str(component.get("id") or "#%d" % index)
            contract = contract_verifier.COMPONENT_CONTRACTS.get(
                str(component.get("type") or "").strip().lower())
            task = (producers.get(contract) or [None])[0] if contract else None
            try:
                history = self.persistence.get_audit_history(task) if task else []
            except Exception:
                history = []
            cycle = audit_feedback.AuditFeedbackController.cycle_history(history)
            used = len(cycle)
            if not used and states.get(task) == "SUCCEEDED":
                # Accepted at its first attempt. Only rejections, and the
                # resolutions that close them, reach the audit log, so that
                # acceptance left no row: the W4 live ledger read "0/3" beside
                # the verdict the same row reported.
                used = 1
            agent = manifest_tables.agent_of(component)
            spec = tree.get(contract_verifier.spec_path(agent)) if agent else None
            score, grade = (contract_verifier.loop_auditor_score(spec, self.repo_root)
                            if spec else (None, "no spec"))
            own = results.get(label, [])
            rows.append({
                "id": label,
                "owner": component.get("assigned_role"),
                "state": self._ledger_state(states.get(task), own, cycle),
                "cycles": "%d/%d" % (used, self.max_attempts),
                "score": "%s (%s)" % (score, grade) if score is not None else "n/a",
                "criteria": "%d/%d passing" % (sum(1 for r in own if r["passed"]),
                                               len(own)),
                "verdict": verdict,
            })
        return rows

    def _ledger_section(self, contract: Dict[str, Any]) -> str:
        provenance = ("Rendered from %s (sha256 %s) and the run ledger."
                      % (contract.get("contract_id", "?"),
                         str(contract.get("sha256") or "")[:12]))
        return manifest_tables.render_section(
            contract["payload"], self._ledger_rows(contract["payload"]), provenance)

    # -- the loop -----------------------------------------------------------

    def run(self) -> RunReport:
        report = RunReport()
        started = time.time()
        completed = self._completed_from_state() | set(self.seed_completed)
        self._apply_human_rejections(report, completed)
        stagnant_rounds = 0
        total_steps = len(self.dag.steps)

        while True:
            report.elapsed_seconds = time.time() - started

            # --- budget: time ------------------------------------------------
            if report.elapsed_seconds > self.wall_clock_seconds:
                return self._finish(report, EXIT_BUDGET,
                                    "wall-clock budget of %.0fs exhausted after %d "
                                    "supersteps" % (self.wall_clock_seconds,
                                                    report.supersteps),
                                    completed, started)

            # --- budget: work units ------------------------------------------
            if report.dispatch_count >= self.max_dispatches:
                return self._finish(report, EXIT_BUDGET,
                                    "dispatch budget of %d tasks exhausted"
                                    % self.max_dispatches, completed, started)

            # --- max_iterations ----------------------------------------------
            if report.supersteps >= self.max_supersteps:
                return self._finish(report, EXIT_MAX_ITERATIONS,
                                    "reached the hard cap of %d supersteps"
                                    % self.max_supersteps, completed, started)

            # --- topological resolution (Kahn, in-degree == 0) ---------------
            # Approvals are re-read here, before every frontier, so the check
            # happens at dispatch time as spec 6.2 requires. A snapshot taken
            # at start-up kept authorising content that had since changed.
            dispatchable, awaiting = self.dag.get_frontier(
                completed, self._refresh_approvals(report))

            # --- escalation_trigger: an unapproved gate blocks the frontier --
            if awaiting:
                report.awaiting_approval = [s["id"] for s in awaiting]
                self._emit(report, "EVT_AWAITING_APPROVAL",
                           {"gates": report.awaiting_approval})
                lapsed = sorted(set(report.awaiting_approval) & self._lapsed)
                return self._finish(
                    report, EXIT_ESCALATION,
                    "halted for human approval on: %s%s"
                    % (", ".join(report.awaiting_approval),
                       ("; the approval of %s lapsed during this run because the "
                        "contracts it reviews changed" % ", ".join(lapsed))
                       if lapsed else ""),
                    completed, started)

            # --- success_predicate -------------------------------------------
            if completed >= set(self.dag.steps.keys()):
                return self._finish(report, EXIT_SUCCESS,
                                    "all %d steps completed" % total_steps,
                                    completed, started)

            # --- budget: the engagement's own, as the approved H1 declares it -
            spent = self._engagement_budget_spent()
            if spent:
                return self._finish(report, EXIT_BUDGET, spent, completed, started)

            # --- no_progress: nothing runnable, yet work remains -------------
            if not dispatchable:
                return self._finish(
                    report, EXIT_NO_PROGRESS,
                    "no dispatchable step and %d of %d incomplete; the graph "
                    "cannot advance" % (total_steps - len(completed), total_steps),
                    completed, started)

            # --- oscillation: the same frontier recurring --------------------
            signature = self._frontier_signature(dispatchable, self._generation)
            if signature in self._frontier_history:
                return self._finish(
                    report, EXIT_OSCILLATION,
                    "frontier %s recurred without the graph advancing"
                    % ", ".join(sorted(s["id"] for s in dispatchable)),
                    completed, started)
            self._frontier_history.append(signature)

            report.supersteps += 1
            superstep = report.supersteps
            closed_this_round = self._execute_superstep(
                report, superstep, dispatchable, completed)

            # --- escalation_trigger: a contract the loop could not close ------
            # Terminal, like an unapproved gate. The spec's FSM ends escalation
            # in "Pausa de Seguridad": the human decides. Continuing would also
            # re-dispatch the escalated task on the next frontier - it never
            # completes, so it stays dispatchable - and the operator would read
            # the resulting harness error instead of the reason it escalated.
            if report.escalations:
                return self._finish(
                    report, EXIT_ESCALATION,
                    self._escalation_reason(report.escalations[0]),
                    completed, started)

            if report.harness_error:
                return self._finish(
                    report, EXIT_ESCALATION,
                    "the harness refused to run: %s" % report.harness_error,
                    completed, started)

            # --- no_progress: a superstep that closes nothing ----------------
            if closed_this_round == 0 and not self._reopened_this_superstep:
                stagnant_rounds += 1
                if stagnant_rounds >= self.no_progress_limit:
                    return self._finish(
                        report, EXIT_NO_PROGRESS,
                        "%d consecutive supersteps closed zero tasks"
                        % stagnant_rounds, completed, started)
            else:
                stagnant_rounds = 0

    # -- one superstep ------------------------------------------------------

    def _execute_superstep(self, report: RunReport, superstep: int,
                           dispatchable: List[Dict[str, Any]],
                           completed: Set[str]) -> int:
        """Run one BSP superstep. Returns how many tasks it closed."""
        self._reopened_this_superstep = False
        # An approved gate node has no work behind it: resolve it here rather than
        # handing it to a harness that would rightly refuse it.
        gates = [s for s in dispatchable if self._is_pure_gate(s)]
        work = [s for s in dispatchable if not self._is_pure_gate(s)]

        closed = 0
        for gate in gates:
            completed.add(gate["id"])
            report.completed.append(gate["id"])
            if self.persistence is not None:
                try:
                    self.persistence.register_tasks(self.dag.name, superstep, [gate])
                    self.persistence.mark_task_state(gate["id"], "SUCCEEDED")
                except Exception:
                    pass
            closed += 1
            self._emit(report, "EVT_GATE_RESOLVED",
                       {"task_id": gate["id"], "superstep": superstep})

        if not work:
            return closed

        # Mark approval explicitly. The harness guard refuses any step that still
        # declares requires_approval, which is correct for an unapproved gate and
        # wrong for approved work - without this marker a self-gated `integrate`
        # step would be blocked forever after being approved.
        prepared = []
        for step in work:
            entry = dict(step)
            if entry.get("requires_approval") and entry["id"] in self._approved_now:
                entry["_approved"] = True
            # Consumed, not copied: a reopened producer carries its defect
            # report on exactly the one dispatch that answers the rejection.
            pending = self._pending_remediation.pop(entry["id"], None)
            if pending is not None:
                entry["_remediation"] = pending
            entry = self._attach_input_contracts(report, entry)
            entry = self._attach_gate_decisions(report, entry)
            entry = self._attach_engagement_criteria(report, entry)
            # Checked before dispatch: an inconsistency between a step's inputs
            # is decidable here, and discovering it downstream costs an audit.
            if not self._check_input_consistency(report, entry, completed):
                continue
            prepared.append(entry)

        if self.persistence is not None:
            try:
                self.persistence.register_tasks(self.dag.name, superstep, prepared)
            except Exception as exc:
                self._emit(report, "EVT_ERROR",
                           {"phase": "register_tasks", "error": str(exc)})

        # --- PRIMITIVE 3: fan-out -----------------------------------------
        try:
            self.adapter.dispatch_frontier(superstep, prepared)
        except hc.HarnessError as exc:
            # A harness that cannot dispatch is an environment problem, and the
            # operator needs to read it. Letting it escape as a traceback, or
            # recording a bare task failure, hides the one fact that explains the
            # run: the smoke test that prompted this reported "FAILED discovery"
            # and nothing else.
            self._emit(report, "EVT_DISPATCH_REFUSED",
                       {"superstep": superstep, "error": str(exc)})
            report.failed.extend(s["id"] for s in prepared)
            report.harness_error = str(exc)
            return closed
        report.dispatch_count += len(prepared)
        task_ids = [s["id"] for s in prepared]
        self._record_dispatches(report, task_ids)

        # --- PRIMITIVE 4: synchronization barrier (fan-in) -----------------
        try:
            results = self.adapter.await_synchronization_barrier(
                superstep, task_ids, self.barrier_timeout_seconds)
        except hc.HarnessTimeout as exc:
            self._emit(report, "EVT_ERROR",
                       {"phase": "barrier", "error": str(exc)})
            # Primitive 6: reclaim anything the timeout left running.
            for tid in task_ids:
                try:
                    self.adapter.enforce_circuit_breaker(tid, None, None)
                except Exception:
                    pass
            report.failed.extend(task_ids)
            return closed

        # --- PRIMITIVE 5: collect, validate, stage --------------------------
        staged_ids = []
        contractless_ids = []
        for tid in task_ids:
            state = (results.get(tid) or {}).get("state", "UNKNOWN")
            if state != "SUCCEEDED":
                report.failed.append(tid)
                self._mark_failed(report, tid, "worker state %s" % state)
                continue
            # A step that declares no `outputs` owes no typed contract. Requiring
            # one turned a successful read-only discovery step into a failure.
            step_def = next((s for s in prepared if s["id"] == tid), {})
            if not step_def.get("outputs"):
                # Finished, but produced nothing to promote. It must NOT go into
                # commit_superstep: that call requires a staged artifact for every
                # id it is given and rolls the whole superstep back otherwise, so
                # one contract-less step would discard its siblings' contracts.
                contractless_ids.append(tid)
                self._emit(report, "EVT_TASK_DONE_NO_CONTRACT", {"task_id": tid})
                continue
            try:
                envelope = hc.validate_envelope(
                    self.adapter.collect_contract_envelope(tid))
            except hc.ContractEnvelopeError as exc:
                # A malformed result is a failure, not a silent skip. Letting it
                # through is how an unvalidated payload reaches the ledger.
                report.failed.append(tid)
                self._emit(report, "EVT_ENVELOPE_REJECTED",
                           {"task_id": tid, "error": str(exc)})
                self._mark_failed(report, tid, "envelope rejected: %s" % exc)
                continue

            if self.persistence is not None:
                try:
                    ok, errors = self.persistence.stage_artifact(
                        tid, superstep, envelope["contract_type"],
                        envelope["payload"])
                    if not ok:
                        report.failed.append(tid)
                        report.rejected[tid] = list(errors or ())
                        self._emit(report, "EVT_STAGING_REJECTED",
                                   {"task_id": tid, "errors": errors})
                        self._mark_failed(
                            report, tid,
                            "staging rejected: %s" % "; ".join(
                                str(e) for e in (errors or ())[:2]))
                        continue
                except Exception as exc:
                    self._emit(report, "EVT_ERROR",
                               {"phase": "stage_artifact", "task_id": tid,
                                "error": str(exc)})

            # --- ACCEPTANCE GATE, between staging and commit -----------------
            # The central spec's FSM (section 5) promotes to committed_contracts
            # only after evaluation. Staging validates the contract's shape;
            # this runs the repository's floor AND the criteria the approved
            # inventory declares. This comment used to claim the second half
            # while the gate received no inventory at all and applied a bar
            # written into the code - which is how the full live run's
            # components closed green while failing ten of fourteen criteria.
            if self.verify_acceptance:
                checks = self._verification_kwargs(tid, envelope)
                if checks.get("inventory_problem"):
                    self._escalate(report, tid, "unjudged",
                                   checks["inventory_problem"],
                                   [checks["inventory_problem"]])
                    continue
                result = contract_verifier.verify(
                    envelope["contract_type"], envelope["payload"],
                    repo_root=self.repo_root, **checks)
                if not result.passed:
                    self._emit(report, "EVT_ACCEPTANCE_FAILED",
                               {"task_id": tid,
                                "contract_type": envelope["contract_type"],
                                "measurements": result.measurements,
                                "findings": result.findings})
                    # A refusal is a decision, not a defect: it goes to a human,
                    # never back to the worker that made it.
                    refusal = contract_verifier.refusal_reason(
                        envelope["contract_type"], envelope["payload"])
                    if refusal:
                        self._escalate(report, tid, "refusal", refusal,
                                       result.findings)
                        continue
                    # The spec's FSM (section 5) does not stop here: a rejected
                    # contract goes back to its producer with the defects, up to
                    # the cycle cap. Before this, the graph halted on the first
                    # rejection and an H2 scoring 80 - with actionable findings -
                    # ended the run instead of earning a second attempt.
                    envelope, result, outcome = self._remediate(
                        report, superstep, step_def, envelope, result,
                        completed=completed)
                    if envelope is None:
                        if outcome in (OUTCOME_REOPENED, OUTCOME_ESCALATED):
                            # Reopened: queued to run again once its producers
                            # redo the work. Escalated: the ledger already says
                            # so, with the reason. Marking either failed here is
                            # what put one task in `completed` and `failed` at
                            # the same time.
                            continue
                        report.failed.append(tid)
                        report.rejected[tid] = result.findings
                        self._mark_failed(
                            report, tid,
                            "acceptance criteria not met: %s"
                            % "; ".join(result.findings[:2]))
                        continue
                self._emit(report, "EVT_ACCEPTANCE_PASSED",
                           {"task_id": tid,
                            "measurements": result.measurements})

            self._promote_files(report, tid, envelope)
            staged_ids.append(tid)
            report.staged.append(tid)

        # --- atomic commit of the superstep ---------------------------------
        if staged_ids and self.persistence is not None:
            try:
                self.persistence.commit_superstep(superstep, staged_ids)
            except Exception as exc:
                self._emit(report, "EVT_ERROR",
                           {"phase": "commit_superstep", "error": str(exc)})

        # Persist completion for everything that finished, contract or not.
        if self.persistence is not None:
            for tid in staged_ids + contractless_ids:
                try:
                    self.persistence.mark_task_state(tid, "SUCCEEDED")
                except Exception as exc:
                    self._emit(report, "EVT_ERROR",
                               {"phase": "mark_task_state", "task_id": tid,
                                "error": str(exc)})

        for tid in staged_ids + contractless_ids:
            completed.add(tid)
            report.completed.append(tid)
            closed += 1

        self._emit(report, "EVT_SUPERSTEP_COMMITTED",
                   {"superstep": superstep, "committed": staged_ids,
                    "no_contract": contractless_ids,
                    "failed": [t for t in task_ids
                               if t not in staged_ids and t not in contractless_ids]})
        return closed

    #: An `inputs` entry naming a contract type rather than a repository file.
    _CONTRACT_INPUT = __import__("re").compile(r"^H[1-5](_|$)")

    def _attach_input_contracts(self, report, step):
        """Hand a step the committed contracts it declares as inputs.

        `inputs` used to resolve only entries naming a file in the repository,
        so a step whose real input is another step's contract received nothing.
        The security auditor ran with H2 and H3 both committed, was told
        "Required inputs: []", went looking on disk, found the repository's own
        agents and escalated rather than audit the wrong artifacts. It was right
        to; the plumbing was what failed.
        """
        wanted = [i for i in (step.get("inputs") or [])
                  if self._CONTRACT_INPUT.match(str(i))]
        if not wanted or self.persistence is None:
            return step
        try:
            contracts = self.persistence.get_committed_contracts(wanted)
        except Exception as exc:
            self._emit(report, "EVT_ERROR",
                       {"phase": "attach_input_contracts",
                        "task_id": step.get("id"), "error": str(exc)})
            return step
        if not contracts:
            # Say it rather than dispatch silently: a consumer with no artifacts
            # cannot do its job, and the operator should see why.
            self._emit(report, "EVT_INPUT_CONTRACTS_MISSING",
                       {"task_id": step.get("id"), "requested": wanted})
            return step
        entry = dict(step)
        entry["_input_contracts"] = contracts
        self._emit(report, "EVT_INPUT_CONTRACTS_ATTACHED",
                   {"task_id": step.get("id"),
                    "types": sorted({c["contract_type"] for c in contracts}),
                    "count": len(contracts)})
        return entry

    def _check_input_consistency(self, report, step, completed):
        """Refuse to dispatch a consumer whose inputs contradict each other.

        Run here, before the harness, because it is decidable in code and the
        alternative is paying a model to notice it. Each round of divergence
        between the specification and the prompt for one agent cost an audit to
        discover, and there was a fresh one every round: first the consolidator's
        diff access, then the reviewer's tool-call budget.

        Returns True when the step may be dispatched.
        """
        # A consumer missing a declared input cannot do its job, and dispatching
        # it anyway spends an agent to be told so. `_attach_input_contracts`
        # already emitted EVT_INPUT_CONTRACTS_MISSING with the comment "say it
        # rather than dispatch silently" - and then dispatched silently. A
        # warning that stops nothing is not a control. The H5 author found this
        # from the other side: it was handed no H1, so it had no component list,
        # no per-component criteria and no budget shares, and it reported the
        # whole handoff as uncertifiable.
        declared = [i for i in (step.get("inputs") or [])
                    if self._CONTRACT_INPUT.match(str(i))]
        contracts = step.get("_input_contracts") or []
        if declared:
            have = {str(c.get("contract_type", "")).split("_")[0].upper()
                    for c in contracts}
            missing = sorted({str(i).split("_")[0].upper() for i in declared} - have)
            if missing:
                task_id = step.get("id")
                reason = ("declared input contract(s) %s were never produced; "
                          "this step cannot be run without them"
                          % ", ".join(missing))
                report.rejected[task_id] = [reason]
                report.failed.append(task_id)
                self._mark_failed(report, task_id, reason)
                return False

        if not contracts:
            return True
        result = contract_verifier.verify_cross_contract(contracts)
        if result.passed:
            return True

        task_id = step.get("id")
        report.rejected[task_id] = result.findings
        self._emit(report, "EVT_INPUT_CONTRACTS_INCONSISTENT",
                   {"task_id": task_id, "findings": result.findings})

        # Only the producers of the contracts that disagree. Every attached
        # contract's producer used to be reopened, which was harmless until the
        # auditor was also handed the approved inventory: an H2/H3 mismatch then
        # sent the inventory back as well, voiding its approval over nothing.
        producers = sorted({c.get("producer_task") for c in contracts
                            if c.get("producer_task")
                            and str(c.get("contract_type", "")).split("_")[0].upper()
                            in contract_verifier.CROSS_CHECKED_TYPES} - {task_id})
        if not producers or completed is None:
            return False

        defect_report = audit_feedback.build_defect_report(
            task_id, "FAIL", 0, result.findings, result.measurements,
            auditor_role="cross-contract-check")
        for producer in producers:
            completed.discard(producer)
            self._pending_remediation[producer] = self._carrying_previous(
                defect_report, producer)
            if self.persistence is not None:
                try:
                    self.persistence.mark_task_state(producer, "PENDING")
                except Exception:
                    pass
            try:
                self.adapter.release_worker(producer)
            except Exception:
                pass
        self._generation += 1
        self._reopened_this_superstep = True
        self._emit(report, "EVT_PRODUCERS_REOPENED",
                   {"auditor": task_id, "producers": producers,
                    "contract_types": ["cross-contract"], "attempt": 0})
        return False

    def _apply_human_rejections(self, report, completed):
        """Send work back when a human rejected the gate that guards it.

        `--reject` recorded the decision and stopped there: the gate stayed
        unapproved, the run halted on it forever, and the reason the human gave
        reached nobody. A human at a gate is the most authoritative evaluator in
        the system and was the only one whose verdict could not return work.

        A rejection is spent once the producers have redone their contracts
        after it - compared by timestamp - so re-running does not reopen the
        same work twice over one decision.
        """
        if self.persistence is None or not self.rejections:
            return
        for gate_id, record in self.rejections.items():
            step = self.dag.steps.get(gate_id) or {}
            # `_CONTRACT_INPUT`, not the finding-text pattern: the latter is
            # word-bounded, and "H2_Agent_Spec_Package" has no word boundary
            # after the 2, so it matched nothing and no producer was reopened.
            targets = [i for i in (step.get("inputs") or [])
                       if self._CONTRACT_INPUT.match(str(i))]
            producers = [p for p in self._producers_of(targets) if p != gate_id]
            if not producers:
                continue

            decided_at = str(record.get("decided_at") or "")
            try:
                contracts = self.persistence.get_committed_contracts(targets)
            except Exception:
                contracts = []
            newest = max((str(c.get("promoted_at") or "") for c in contracts),
                         default="")
            if newest and decided_at and newest > decided_at:
                continue    # already answered

            defect_report = audit_feedback.build_defect_report(
                gate_id, "FAIL", 0,
                ["human rejected %s: %s" % (gate_id, record.get("rationale", ""))],
                {"rejected_by": record.get("approver", "")},
                auditor_role="human-reviewer")
            for producer in producers:
                completed.discard(producer)
                self._pending_remediation[producer] = self._carrying_previous(
                    defect_report, producer)
                try:
                    self.persistence.mark_task_state(producer, "PENDING")
                except Exception:
                    pass
                try:
                    self.adapter.release_worker(producer)
                except Exception:
                    pass
            self._generation += 1
            self._emit(report, "EVT_HUMAN_REJECTION_APPLIED",
                       {"gate": gate_id, "producers": producers,
                        "approver": record.get("approver", ""),
                        "rationale": record.get("rationale", "")})

    def _promote_files(self, report, task_id, envelope):
        """Copy an accepted integration's files out of the worker's workspace.

        A private ecosystem lives in the working tree, not in the history, so
        committing is not how it persists - and an isolated worker's files are
        isolated from the repository too. Twelve correct files sat inside a
        worktree on `subagent/integrate`, at a git-ignored path, where merging
        the branch would carry them nowhere.

        The engine copies, not the agent: isolation holds during the work, the
        promotion is one explicit auditable step afterwards, and each path is
        checked to be inside the declared target before anything is written.
        """
        payload = envelope.get("payload") or {}
        if envelope.get("contract_type", "").split("_")[0].upper() != "H7":
            return
        if not payload.get("integrated"):
            return

        workspace = None
        try:
            workspace = self.adapter.worker_workspace(task_id)
        except Exception:
            pass
        if not workspace or not os.path.isdir(workspace):
            return

        target = str(payload.get("target_path") or "").strip().rstrip("/")
        if not target:
            return
        repo_root = os.path.abspath(self.repo_root)
        promoted, refused = [], []
        for rel in payload.get("files_written") or []:
            rel = str(rel).replace("\\", "/").lstrip("/")
            # Refuse anything outside the declared target. A record that names a
            # path it was not authorised to touch is the one case where copying
            # would be worse than losing the file.
            if not rel.startswith(target + "/") and rel != target:
                refused.append(rel)
                continue
            source = os.path.join(workspace, rel)
            if not os.path.isfile(source):
                refused.append(rel)
                continue
            destination = os.path.join(repo_root, rel)
            generated = self._generated_manifests.get(task_id)
            try:
                os.makedirs(os.path.dirname(destination), exist_ok=True)
                if generated is not None and rel == target + "/MANIFEST.md":
                    # The manifest the gate verified, generated ledger included:
                    # not the worker's copy, which never had those tables.
                    with open(destination, "w", encoding="utf-8",
                              newline="\n") as fh:
                        fh.write(generated)
                else:
                    shutil.copy2(source, destination)
                promoted.append(rel)
            except OSError as exc:
                self._emit(report, "EVT_ERROR",
                           {"phase": "promote_files", "task_id": task_id,
                            "path": rel, "error": str(exc)})
        self._emit(report, "EVT_FILES_PROMOTED",
                   {"task_id": task_id, "target_path": target,
                    "promoted": len(promoted), "refused": refused})

    def _mark_failed(self, report, task_id, reason):
        """Record a terminal failure in the ledger, with why.

        Every failure path used to append to `report.failed` and move on without
        touching persistence, so a task whose envelope could not be collected was
        left PENDING. The ledger then said the work had not run when in fact it
        had run, produced 14,676 characters, and been refused - the one state
        that is worse than FAILED, because it reads as "never attempted".
        """
        self._emit(report, "EVT_TASK_FAILED",
                   {"task_id": task_id, "reason": reason})
        if self.persistence is None:
            return
        try:
            self.persistence.mark_task_state(task_id, "FAILED")
        except Exception as exc:
            self._emit(report, "EVT_ERROR",
                       {"phase": "mark_task_state", "task_id": task_id,
                        "error": str(exc)})

    def _stage(self, report, task_id, superstep, envelope):
        """Stage a contract for commit. False means staging refused it."""
        if self.persistence is None:
            return True
        try:
            ok, errors = self.persistence.stage_artifact(
                task_id, superstep, envelope["contract_type"],
                envelope["payload"])
        except Exception as exc:
            self._emit(report, "EVT_ERROR",
                       {"phase": "stage_artifact", "task_id": task_id,
                        "error": str(exc)})
            return True
        if not ok:
            self._emit(report, "EVT_STAGING_REJECTED",
                       {"task_id": task_id, "errors": errors})
        return ok

    def _remediate(self, report, superstep, step, envelope, result,
                   completed=None):
        """Run the evaluator-optimizer loop for one rejected contract.

        Returns `(envelope, result)` once a remediated contract clears its
        acceptance criteria, or `(None, result)` when the loop stopped: the cap
        was reached, the producer oscillated, it stopped improving, or the
        harness could not carry out the retry.

        The audit trail is written by the controller rather than here. It was
        written here once, with the attempt number hardcoded to 1, which made
        every rejection in the ledger look like a first attempt no matter how
        many had been spent.
        """
        task_id = step.get("id")

        # An audit that rejects other people's work is not remediated by asking
        # the auditor to audit again: the fix belongs to whoever produced the
        # artifact. When the verdict names the contract types it rejected, those
        # producers are reopened and the graph re-runs them, the auditor included.
        targets = (result.measurements or {}).get("remediation_targets")
        if targets and completed is not None:
            producers = [p for p in self._producers_of(targets) if p != task_id]
            if producers:
                score = int((result.measurements or {}).get("score", 0) or 0)
                defect_report = audit_feedback.build_defect_report(
                    task_id, "FAIL", score, result.findings, result.measurements,
                    max_attempts=self.max_attempts)
                decision = self.feedback.process_verdict(
                    task_id, defect_report, envelope["payload"])
                if decision["action"] != audit_feedback.ACTION_REMEDIATE:
                    escalation = {
                        "task_id": task_id,
                        "exit_condition": decision.get("exit_condition",
                                                       EXIT_ESCALATION),
                        "attempt": decision.get("attempt"),
                        "reason": decision.get("reason", ""),
                        "findings": result.findings,
                    }
                    report.escalations.append(escalation)
                    self._emit(report, "EVT_REMEDIATION_ESCALATED", escalation)
                    return None, result, OUTCOME_FAILED

                defect_report["metadata"]["attempt_number"] = decision["attempt"]
                for producer in producers:
                    completed.discard(producer)
                    self._pending_remediation[producer] = self._carrying_previous(
                        defect_report, producer)
                    # Reopening means it runs again, so the finished worker has
                    # to go. Without this the re-dispatch hit "worker already
                    # spawned" and the harness refused the whole superstep.
                    try:
                        self.adapter.release_worker(producer)
                    except Exception:
                        pass
                    if self.persistence is not None:
                        try:
                            self.persistence.mark_task_state(producer, "PENDING")
                        except Exception:
                            pass
                # The auditor re-runs too, over the redone artifacts, so its
                # own finished worker is released alongside the producers'.
                try:
                    self.adapter.release_worker(task_id)
                except Exception:
                    pass
                self._reopened_this_superstep = True
                self._generation += 1
                self._emit(report, "EVT_PRODUCERS_REOPENED",
                           {"auditor": task_id, "producers": producers,
                            "contract_types": list(targets),
                            "attempt": decision["attempt"]})
                # Reopened, not failed. The auditor returns to the frontier once
                # its producers finish, and its ledger state stays PENDING -
                # which is what pending re-execution actually is.
                return None, result, OUTCOME_REOPENED

        # Hard local bound, independent of the controller. The controller derives
        # the attempt number from the history it reads back, so a ledger that
        # errors on every read makes every attempt look like the first and the
        # cap never fires. A loop whose only brake is an external read is not a
        # bounded loop, and this repository does not ship those.
        for _ in range(max(1, self.max_attempts)):
            score = int((result.measurements or {}).get("score", 0) or 0)
            defect_report = audit_feedback.build_defect_report(
                task_id, "FAIL", score, result.findings, result.measurements,
                max_attempts=self.max_attempts)

            decision = self.feedback.process_verdict(
                task_id, defect_report, envelope["payload"])

            if decision["action"] != audit_feedback.ACTION_REMEDIATE:
                escalation = {
                    "task_id": task_id,
                    "exit_condition": decision.get("exit_condition",
                                                   EXIT_ESCALATION),
                    "attempt": decision.get("attempt"),
                    "reason": decision.get("reason", ""),
                    "findings": result.findings,
                }
                report.escalations.append(escalation)
                self._emit(report, "EVT_REMEDIATION_ESCALATED", escalation)
                return None, result, OUTCOME_FAILED

            attempt = decision["attempt"]
            defect_report["metadata"]["attempt_number"] = attempt
            self._emit(report, "EVT_REMEDIATION_DISPATCHED",
                       {"task_id": task_id, "attempt": attempt,
                        "max_attempts": self.max_attempts,
                        "defects": len(defect_report["defects"])})

            # The contract under repair travels with its defects: it was staged
            # and rejected, never committed, so nothing else would carry it.
            # Attached after the ledger has logged the report, so the audit
            # trail does not store a copy of every payload it rejects.
            dispatched = dict(defect_report)
            dispatched["previous_contracts"] = [{
                "contract_type": envelope.get("contract_type"),
                "contract_id": "rejected at attempt %s, not committed" % attempt,
                "payload": envelope.get("payload")}]
            try:
                self.adapter.compile_remediation(
                    task_id, dispatched, step=step, superstep=superstep)
            except hc.HarnessError as exc:
                self._emit(report, "EVT_ERROR",
                           {"phase": "compile_remediation", "task_id": task_id,
                            "error": str(exc)})
                return None, result, OUTCOME_FAILED
            report.dispatch_count += 1
            self._record_dispatches(report, [task_id])

            try:
                results = self.adapter.await_synchronization_barrier(
                    superstep, [task_id], self.barrier_timeout_seconds)
            except hc.HarnessTimeout as exc:
                self._emit(report, "EVT_ERROR",
                           {"phase": "remediation_barrier", "task_id": task_id,
                            "error": str(exc)})
                try:
                    self.adapter.enforce_circuit_breaker(task_id, None, None)
                except Exception:
                    pass
                return None, result, OUTCOME_FAILED

            if (results.get(task_id) or {}).get("state") != "SUCCEEDED":
                self._emit(report, "EVT_TASK_FAILED",
                           {"task_id": task_id, "state": "REMEDIATION_FAILED"})
                return None, result, OUTCOME_FAILED

            try:
                envelope = hc.validate_envelope(
                    self.adapter.collect_contract_envelope(task_id))
            except hc.ContractEnvelopeError as exc:
                self._emit(report, "EVT_ENVELOPE_REJECTED",
                           {"task_id": task_id, "error": str(exc)})
                return None, result, OUTCOME_FAILED

            if not self._stage(report, task_id, superstep, envelope):
                return None, result, OUTCOME_FAILED

            checks = self._verification_kwargs(task_id, envelope)
            if checks.get("inventory_problem"):
                self._escalate(report, task_id, "unjudged",
                               checks["inventory_problem"],
                               [checks["inventory_problem"]])
                return None, result, OUTCOME_ESCALATED
            result = contract_verifier.verify(
                envelope["contract_type"], envelope["payload"],
                repo_root=self.repo_root, **checks)
            if result.passed:
                self.feedback.record_resolution(
                    task_id, envelope["payload"],
                    score=int((result.measurements or {}).get(
                        "score", audit_feedback.DEFAULT_SCORE_THRESHOLD) or
                        audit_feedback.DEFAULT_SCORE_THRESHOLD),
                    measurements=result.measurements)
                self._emit(report, "EVT_REMEDIATION_ACCEPTED",
                           {"task_id": task_id, "attempt": attempt,
                            "measurements": result.measurements})
                return envelope, result, OUTCOME_ACCEPTED

            self._emit(report, "EVT_ACCEPTANCE_FAILED",
                       {"task_id": task_id, "attempt": attempt,
                        "contract_type": envelope["contract_type"],
                        "measurements": result.measurements,
                        "findings": result.findings})

            # A worker that fixed its defect and then declined to act has made
            # a decision. Another attempt would press it to reverse that.
            refusal = contract_verifier.refusal_reason(
                envelope["contract_type"], envelope["payload"])
            if refusal:
                self._escalate(report, task_id, "refusal", refusal,
                               result.findings)
                return None, result, OUTCOME_ESCALATED

        # Reached only when the controller kept authorising attempts past the
        # cap, which means its history is not being recorded. Escalate on the
        # local bound rather than continue.
        escalation = {
            "task_id": task_id,
            "exit_condition": EXIT_MAX_ITERATIONS,
            "attempt": self.max_attempts,
            "reason": ("remediation ran the full cap of %d attempts without the "
                       "feedback controller terminating it; the audit history is "
                       "probably not being persisted"
                       % max(1, self.max_attempts)),
            "findings": result.findings,
        }
        report.escalations.append(escalation)
        self._emit(report, "EVT_REMEDIATION_ESCALATED", escalation)
        return None, result, OUTCOME_FAILED

    # -- termination --------------------------------------------------------

    def _finish(self, report: RunReport, condition: str, reason: str,
                completed: Set[str], started: float) -> RunReport:
        # A run that escalated did not merely stall. `no_progress` is what the
        # graph observes afterwards - the frontier stops moving because the
        # escalated task never completes - but the reason the operator needs is
        # the escalation, not its downstream symptom. The more specific
        # diagnosis wins, as it does inside the feedback controller.
        if report.escalations and condition in (EXIT_NO_PROGRESS,
                                                EXIT_MAX_ITERATIONS):
            first = report.escalations[0]
            condition = EXIT_ESCALATION
            reason = (self._escalation_reason(first)
                      if first.get("kind") in ("refusal", "unjudged") else
                      "remediation escalated on %s (%s): %s"
                      % (first["task_id"], first["exit_condition"],
                         first["reason"]))
        report.exit_condition = condition
        report.reason = reason
        report.elapsed_seconds = time.time() - started
        report.completed = sorted(set(report.completed) | set(completed))
        self._emit(report, "EVT_RUN_FINISHED",
                   {"exit_condition": condition, "reason": reason,
                    "supersteps": report.supersteps})
        return report
