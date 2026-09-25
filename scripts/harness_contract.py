#!/usr/bin/env python3
"""Harness X abstraction contract: the seven canonical primitives.

This module makes executable the contract specified in
documentation/delivery/fase-2-orquestacion-logica-central.md section 2.2.

Why it exists. The specification defines a deterministic control plane that drives
any execution environment through seven invariant primitives. Before this module,
none of the seven existed in code: `BaseHarnessAdapter` declared two unrelated
methods (`compile_dispatch`, `compile_remediation`), and the capabilities the
primitives describe were scattered across three scripts that did not call each
other. The control plane could compute a frontier and print a dispatch plan, but
nothing closed the loop - workers wrote result.json files that nothing ever read.

The point of an abstraction contract is that more than one thing implements it and
the same tests hold all of them. `SimulatedHarnessAdapter` below exists for that
reason, not as a placeholder: it closes the BSP cycle deterministically, at zero
cost, so the orchestration engine can be tested in CI without spawning agents or
spending tokens. A contract that only one implementation satisfies is a description,
not a contract.

Python 3.8+ standard library only. Deterministic. No network, no LLM calls.
"""

import hashlib
import json
import sys
import time
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# ERRORS
# ---------------------------------------------------------------------------

class HarnessError(RuntimeError):
    """Base class for harness-level failures."""


class HarnessTimeout(HarnessError):
    """A synchronization barrier expired before all workers finished."""


class ContractEnvelopeError(HarnessError):
    """A worker returned something that is not a valid Canonical Contract Envelope."""


# ---------------------------------------------------------------------------
# CANONICAL CONTRACT ENVELOPE
# ---------------------------------------------------------------------------

ENVELOPE_SCHEMA = "agentic-config-hub/contracts/v1"


def build_envelope(task_id: str, contract_type: str, payload: Dict[str, Any],
                   producer: str = "") -> Dict[str, Any]:
    """Wrap a produced artifact in the Canonical Contract Envelope.

    The checksum covers the payload only, so envelope metadata can grow without
    invalidating a signature recorded earlier.
    """
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=True,
                           separators=(",", ":"))
    return {
        "$schema": ENVELOPE_SCHEMA,
        "contract_type": contract_type,
        "task_id": task_id,
        "producer": producer,
        "payload": payload,
        "payload_sha256": hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
    }


def normalize_envelope(envelope: Dict[str, Any]) -> Dict[str, Any]:
    """Fill in a payload checksum the producer did not provide.

    A worker is a language model; requiring it to compute a SHA-256 correctly would
    fail often and for reasons that have nothing to do with the work. The adapter is
    deterministic code, so it hashes what it actually received on collection. Every
    collected envelope therefore carries a checksum binding it to its payload,
    without asking an LLM to do arithmetic.
    """
    if not isinstance(envelope, dict) or "payload" not in envelope:
        return envelope
    if not envelope.get("payload_sha256"):
        canonical = json.dumps(envelope["payload"], sort_keys=True,
                               ensure_ascii=True, separators=(",", ":"))
        envelope["payload_sha256"] = hashlib.sha256(
            canonical.encode("utf-8")).hexdigest()
    return envelope


def validate_envelope(envelope: Any) -> Dict[str, Any]:
    """Return the envelope if it is well formed, else raise ContractEnvelopeError.

    Validation happens at the boundary, where a malformed worker result is cheap to
    reject. Letting an unvalidated payload into the ledger is how a staging table
    ends up holding data no schema describes.
    """
    if not isinstance(envelope, dict):
        raise ContractEnvelopeError("envelope must be a JSON object, got %s"
                                    % type(envelope).__name__)
    for field in ("contract_type", "task_id", "payload"):
        if field not in envelope:
            raise ContractEnvelopeError("envelope is missing required field '%s'" % field)
    if not isinstance(envelope["payload"], dict):
        raise ContractEnvelopeError("envelope 'payload' must be a JSON object")

    recorded = envelope.get("payload_sha256")
    if recorded:
        canonical = json.dumps(envelope["payload"], sort_keys=True, ensure_ascii=True,
                               separators=(",", ":"))
        actual = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        if actual != recorded:
            raise ContractEnvelopeError(
                "envelope payload_sha256 does not match its payload for task '%s'"
                % envelope["task_id"])
    return envelope


# ---------------------------------------------------------------------------
# THE CONTRACT
# ---------------------------------------------------------------------------

class IHarnessAdapter(object):
    """The seven canonical primitives a Harness X must expose.

    Signatures follow the specification exactly (central spec, section 2.2). An
    adapter is governable by the deterministic control plane when, and only when,
    it implements all seven and passes the shared conformance suite in
    tests/test_harness_contract.py.

    Implementations must be side-effect honest: a primitive that silently does
    nothing is worse than one that raises, because the orchestrator cannot tell the
    difference between "done" and "never happened" - which is precisely how the
    pre-contract runner ended up discarding every worker result.
    """

    #: Human-readable name used in events and error messages.
    name = "abstract"

    # -- PRIMITIVE 1 --------------------------------------------------------
    def register_agent(self, agent_name: str, system_prompt: str,
                       tools: List[str], isolation_policy: str) -> Any:
        """Declare or compile an agent role into the harness catalog."""
        raise NotImplementedError

    # -- PRIMITIVE 2 --------------------------------------------------------
    def spawn_isolated_worker(self, task_id: str, agent_name: str,
                              isolation_mode: str) -> Any:
        """Create an execution unit with physical isolation (worktree, sandbox, branch)."""
        raise NotImplementedError

    # -- PRIMITIVE 3 --------------------------------------------------------
    def dispatch_frontier(self, superstep: int,
                          frontier_tasks: List[Dict[str, Any]]) -> Any:
        """Inject the topological frontier concurrently, as one atomic batch.

        Implementations MUST refuse a frontier containing a step that declares
        `requires_approval: true` without a recorded approval. A gate that reaches
        a harness has already failed, whatever the harness then does with it.
        """
        raise NotImplementedError

    # -- PRIMITIVE 4 --------------------------------------------------------
    def await_synchronization_barrier(self, superstep: int, task_ids: List[str],
                                      timeout_seconds: float) -> Dict[str, Any]:
        """Block until every worker finishes or the timeout expires (BSP fan-in).

        Returns a mapping of task_id to a status record. Raising HarnessTimeout is
        permitted; returning early with workers still running is not.
        """
        raise NotImplementedError

    # -- PRIMITIVE 5 --------------------------------------------------------
    def collect_contract_envelope(self, task_id: str) -> Dict[str, Any]:
        """Extract and parse the worker's typed artifact.

        This is the primitive whose absence broke the cycle: workers wrote
        result.json files that nothing read, so no artifact was ever staged and no
        superstep was ever committed.
        """
        raise NotImplementedError

    # -- PRIMITIVE 6 --------------------------------------------------------
    def enforce_circuit_breaker(self, task_id: str, pid: Optional[int],
                                cleanup_path: Optional[str]) -> bool:
        """Destroy orphaned process trees and release exclusive locks."""
        raise NotImplementedError

    # -- PRIMITIVE 7 --------------------------------------------------------
    def stream_ipc_events(self, event_type: str, payload: Dict[str, Any]) -> None:
        """Emit a typed NDJSON event toward the UI or telemetry collector."""
        raise NotImplementedError

    # -- REMEDIATION CAPABILITY ---------------------------------------------
    # Not an eighth primitive: the seven are the invariant surface every adapter
    # must implement, and `CANONICAL_PRIMITIVES` below stays at seven so the
    # conformance suite keeps measuring the same contract. Remediation is the
    # feedback half of the loop the central spec draws in section 8
    # (`D->>HX: compile_remediation(task_id, defect_report)`), and it is
    # expressible in terms of primitive 3 - which is why it ships with a working
    # default rather than a NotImplementedError. An adapter that can dispatch a
    # frontier can already re-dispatch one task carrying its defect report.
    def worker_workspace(self, task_id: str) -> Optional[str]:
        """Where this worker's files are, or None if it has no filesystem.

        Needed because an isolated worker's output is isolated too. An
        integration targeting a git-ignored path produced twelve correct files
        inside a worktree on a branch, where - as the agent itself pointed out -
        merging that branch would carry them nowhere. Isolation protects the
        repository during the work; it must not swallow the work afterwards.
        """
        worker = getattr(self, "workers", {}).get(task_id) or {}
        return worker.get("workspace")

    def release_worker(self, task_id: str) -> None:
        """Release a finished worker so the task can be dispatched again.

        Default is a no-op: an adapter whose `dispatch_frontier` reuses an
        existing worker (the right behaviour for remediation, which patches the
        previous attempt in place) needs nothing here.
        """
        return None

    def compile_remediation(self, task_id: str, defect_report: Dict[str, Any],
                            step: Optional[Dict[str, Any]] = None,
                            superstep: int = 0) -> Any:
        """Re-dispatch one task carrying the defects its audit raised.

        The defect report travels on the step under `_remediation`, so an adapter
        renders it into whatever its harness understands (a prompt section, a
        tool argument) without this contract prescribing a format.
        """
        remediation_step = dict(step or {"id": task_id})
        remediation_step["id"] = task_id
        remediation_step["_remediation"] = defect_report
        self.release_worker(task_id)
        return self.dispatch_frontier(superstep, [remediation_step])


#: The seven primitive names, in specification order. The conformance suite and the
#: orchestrator both read this rather than hardcoding a list, so adding a primitive
#: to the contract cannot silently leave either of them behind.
CANONICAL_PRIMITIVES = (
    "register_agent",
    "spawn_isolated_worker",
    "dispatch_frontier",
    "await_synchronization_barrier",
    "collect_contract_envelope",
    "enforce_circuit_breaker",
    "stream_ipc_events",
)


def missing_primitives(adapter: Any) -> List[str]:
    """Primitives an adapter fails to override. Empty list means contract-complete."""
    missing = []
    for prim in CANONICAL_PRIMITIVES:
        impl = getattr(type(adapter), prim, None)
        if impl is None or impl is getattr(IHarnessAdapter, prim, None):
            missing.append(prim)
    return missing


#: The component the simulated H2 and H3 both describe. They are two views of
#: one agent, so they must name it the same way; keying either on the producing
#: agent instead made the pair look inconsistent to the cross-contract check.
SIMULATED_COMPONENT = "cs-simulated-component"

#: The six canonical conditions, shared by both contracts for that component.
#: A prompt package that restates them in its own words is how a specification
#: saying "8 tool calls" shipped as a prompt saying "5".
SIMULATED_EXITS = {
    "max_iterations": "3 audit cycles",
    "no_progress": "2 cycles without score increase",
    "oscillation": "SHA-256 payload hash repeats within 3 cycles",
    "budget": "20000 tokens per component",
    "success_predicate": "loop_auditor score >= 90",
    "escalation_trigger": "any Red Line hit or 3 failed cycles",
}

#: A specification that genuinely reaches HARDENED on `loop_auditor.py`. The
#: simulated producer emits this only after a remediation cycle, so a test can
#: observe the loop converging on the repository's own rubric rather than on a
#: score this module invented for itself.
HARDENED_SPEC_MARKDOWN = """# %s

## Phase Protocol
Phase 1 DISCOVERY (read-only): gather facts; no writes occur in this phase.
Phase 2 MANIFEST: declare every file to change, with risks and a rollback plan.
Phase 3 HUMAN GATE: a human approves, edits or rejects the manifest.
Phase 4 IMPLEMENTATION: execute strictly against the approved manifest.
Phase 5 SELF-REVIEW & HANDOFF: audit the diff and produce a handoff report.

## Exit Conditions
- max_iterations: 3 audit cycles per component, a hard cap.
- no_progress: 2 consecutive iterations without state change stop the loop.
- oscillation: a repeated action or duplicate call within a window of 4 stops it.
- budget: 20000 tokens and 20 tool calls per component; exceeding either aborts.
- success_predicate: loop_auditor score >= 90.
- escalation_trigger: any Red Line hit escalates to the requesting human.

## Boundaries
Allowed paths: the approved component folder only. Forbidden: any file absent
from the manifest; such edits are out-of-scope by definition.
Allowed tools: Read, Write, Grep, Glob. Every other tool is outside the tool
allowlist and must not be invoked.

## Approval
Any irreversible action (delete, overwrite, publish) requires explicit human
confirmation at the human gate before it executes.

## Output Contract
The run ends with a handoff report: manifest diff, verification results, and
open risks.
"""


def lines_deficient_spec(agent_name):
    """The pre-remediation artifact: well formed, and nowhere near HARDENED."""
    blank_line = chr(10) + chr(10)
    return "# %s%sSimulated agent specification." % (agent_name, blank_line)


# ---------------------------------------------------------------------------
# SIMULATED ADAPTER
# ---------------------------------------------------------------------------

class SimulatedHarnessAdapter(IHarnessAdapter):
    """A complete, deterministic Harness X that spawns nothing.

    It closes the BSP cycle end to end - register, spawn, dispatch, barrier,
    collect, breaker, events - using in-memory bookkeeping and synthetic contract
    envelopes derived from each step's declared `outputs`. Two runs over the same
    workflow produce byte-identical envelopes.

    This is what lets the orchestration engine be tested at all. Testing a BSP loop
    against a real harness means spending tokens and minutes per assertion, so in
    practice the loop would go untested, which is how an orchestrator ends up
    shipping without ever having completed a superstep.

    It is a test and dry-run double, not a mock: it implements the real contract and
    is held to the same conformance suite as the production adapter.
    """

    name = "simulated"

    def __init__(self, fail_tasks: Optional[List[str]] = None,
                 emit_to: Optional[List[Dict[str, Any]]] = None,
                 unremediable_tasks: Optional[List[str]] = None,
                 failing_audits: Optional[List[str]] = None,
                 risky_audits: Optional[List[str]] = None,
                 refusing_integrations: Optional[List[str]] = None):
        #: Task ids that should report failure, for exercising remediation paths.
        self.fail_tasks = set(fail_tasks or ())
        #: Task ids whose remediation never improves the artifact. The double
        #: must be able to model a producer that cannot converge, or the only
        #: reachable outcome is success and the escalation path stays untested.
        self.unremediable_tasks = set(unremediable_tasks or ())
        #: task_id -> remediation attempts applied so far.
        self.remediations = {}
        #: Audit tasks whose first verdict is FAIL. Without this the double
        #: can only ever emit a passing H4, which is exactly why the missing
        #: H4 acceptance gate survived every test: no suite could produce a
        #: rejection for it to mishandle.
        self.failing_audits = set(failing_audits or ())
        #: Audit tasks that pass WITH RISKS: one HIGH and one MEDIUM finding. It
        #: is the verdict a real auditor returns for anything that reads
        #: untrusted input, and the one whose risks a human must accept by id.
        self.risky_audits = set(risky_audits or ())
        #: Integration tasks that decline to integrate and say why. A double
        #: that always integrates cannot show that a refusal reaches a human
        #: rather than a retry.
        self.refusing_integrations = set(refusing_integrations or ())
        #: audit task_id -> how many verdicts it has produced so far.
        self._audit_rounds = {}
        #: Collected events; when a list is passed in, events append to it instead.
        self.events = emit_to if emit_to is not None else []
        self.registered_agents = {}
        self.workers = {}
        self.dispatched = []
        self.breaker_calls = []

    # -- PRIMITIVE 1 --------------------------------------------------------
    def register_agent(self, agent_name, system_prompt, tools, isolation_policy):
        record = {
            "agent_name": agent_name,
            "system_prompt_sha256": hashlib.sha256(
                (system_prompt or "").encode("utf-8")).hexdigest(),
            "tools": list(tools or ()),
            "isolation_policy": isolation_policy,
        }
        self.registered_agents[agent_name] = record
        return record

    # -- PRIMITIVE 2 --------------------------------------------------------
    def spawn_isolated_worker(self, task_id, agent_name, isolation_mode):
        if task_id in self.workers:
            raise HarnessError("worker for task '%s' already spawned" % task_id)
        worker = {
            "task_id": task_id,
            "agent_name": agent_name,
            "isolation_mode": isolation_mode,
            "pid": None,           # nothing is spawned; honest about it
            "workspace": "simulated://%s" % task_id,
            "state": "RUNNING",
        }
        self.workers[task_id] = worker
        return worker

    # -- PRIMITIVE 3 --------------------------------------------------------
    def dispatch_frontier(self, superstep, frontier_tasks):
        # An approved step carries an explicit marker. Without it the guard would
        # block a self-gated action forever after it was approved - correct for an
        # unapproved gate, wrong for approved work.
        gated = [t.get("id", "?") for t in frontier_tasks
                 if t.get("requires_approval") and not t.get("_approved")]
        if gated:
            raise HarnessError(
                "refusing to dispatch steps awaiting human approval: %s"
                % ", ".join(gated))

        dispatched = []
        for task in frontier_tasks:
            tid = task["id"]
            agent = task.get("agent", "unassigned")
            mode = "branch" if task.get("type", "action") == "action" else "inherit"
            self.spawn_isolated_worker(tid, agent, mode)
            self.workers[tid]["step"] = task
            dispatched.append(tid)
        self.dispatched.append({"superstep": superstep, "task_ids": dispatched})
        self.stream_ipc_events("EVT_DISPATCHED",
                               {"superstep": superstep, "task_ids": dispatched})
        return dispatched

    # -- PRIMITIVE 4 --------------------------------------------------------
    def await_synchronization_barrier(self, superstep, task_ids, timeout_seconds):
        results = {}
        for tid in task_ids:
            worker = self.workers.get(tid)
            if worker is None:
                raise HarnessError("barrier waited on task '%s', which was never "
                                   "dispatched" % tid)
            failed = tid in self.fail_tasks
            worker["state"] = "FAILED" if failed else "SUCCEEDED"
            results[tid] = {"task_id": tid, "state": worker["state"],
                            "returncode": 1 if failed else 0}
        self.stream_ipc_events("EVT_BARRIER_RELEASED",
                               {"superstep": superstep, "results": results})
        return results

    # -- PRIMITIVE 5 --------------------------------------------------------
    def collect_contract_envelope(self, task_id):
        worker = self.workers.get(task_id)
        if worker is None:
            raise ContractEnvelopeError("no worker for task '%s'" % task_id)
        if worker["state"] == "FAILED":
            raise ContractEnvelopeError("task '%s' failed; no envelope produced"
                                        % task_id)
        step = worker.get("step", {})
        outputs = step.get("outputs") or ["H2_Agent_Spec_Package"]
        contract_type = str(outputs[0]).split("_")[0] or "H2"
        remediated = (self.remediations.get(task_id, 0) > 0
                      and task_id not in self.unremediable_tasks)
        # A rejected audit passes on its SECOND round, once its producers have
        # been sent back and have redone the work. Counting this auditor's own
        # rounds is the only honest signal: keying off `self.remediations`
        # instead made the verdict pass immediately, because an unrelated
        # producer had already remediated its own sub-threshold first draft.
        if contract_type == "H4":
            self._audit_rounds[task_id] = self._audit_rounds.get(task_id, 0) + 1
        audit_passes = (task_id not in self.failing_audits
                        or self._audit_rounds.get(task_id, 0) > 1)
        payload = self.synthesize_payload(
            contract_type, task_id, worker["agent_name"],
            remediated=remediated, audit_passes=audit_passes,
            audit_risks=task_id in self.risky_audits,
            integration_refused=task_id in self.refusing_integrations)
        return build_envelope(task_id, contract_type, payload,
                              producer=worker["agent_name"])

    @staticmethod
    def synthesize_payload(contract_type: str, task_id: str,
                           agent_name: str,
                           remediated: bool = False,
                           audit_passes: bool = True,
                           audit_risks: bool = False,
                           integration_refused: bool = False) -> Dict[str, Any]:
        """A schema-valid payload for the requested contract type.

        These satisfy the real H1-H5 validation rules, not a loose shape. A double
        that produces artifacts the production validator would reject does not
        exercise the staging path at all: the orchestrator would fail every task,
        the graph would never advance, and the test would be measuring rejection
        rather than the cycle it claims to cover. Found exactly that way.
        """
        base = {"task_id": task_id, "agent_name": agent_name, "simulated": True}
        if contract_type == "H1":
            base.update({
                "components": [{
                    "id": "%s-component" % task_id,
                    "type": "agent",
                    # The role that builds agents in team-development. Assigning
                    # it to whoever wrote the inventory would be the DEV-8
                    # defect, and the routing check now rejects exactly that.
                    "assigned_role": "cs-agent-designer",
                    # Typed, as every real inventory's criteria must be, and met
                    # only by the remediated specification: the first draft fails
                    # SIM-1, so the loop converges on a criterion the gate
                    # actually runs rather than on one this double invented.
                    "acceptance_criteria": [
                        {"id": "SIM-1", "check": "loop_auditor_min_score",
                         "target": "agents/%s.md" % SIMULATED_COMPONENT,
                         "min_score": 90},
                        {"id": "SIM-2", "check": "json_pointer",
                         "target": "agents/tools/%s.tools.json" % SIMULATED_COMPONENT,
                         "pointer": "/name", "op": "equals", "value": "noop"},
                    ],
                }],
                # Generous enough never to stop a simulated cycle, and in the
                # one unit the engine meters.
                "budget_total": 100,
                "budget_unit": "dispatches",
            })
        elif contract_type == "H3":
            base.update({
                # Keyed on the COMPONENT, not on the agent that produced this
                # contract. H2 and H3 describe the same component from two
                # sides, and a double that names them differently makes the
                # cross-contract check reject its own fixtures - while a real
                # pair that disagreed would look no different.
                "agent_name": [SIMULATED_COMPONENT],
                "system_prompt": {SIMULATED_COMPONENT:
                                  "Simulated prompt for %s." % SIMULATED_COMPONENT},
                "exit_conditions": {SIMULATED_COMPONENT: dict(SIMULATED_EXITS)},
                "eval_set": [{"input": "case-1", "expected": "ok"}],
                # Flat, matching what `stage_artifact` enforces and what live
                # agents are instructed to emit. The double must produce the
                # shape the real producers produce, or it tests a contract the
                # system does not actually use.
                "baseline_scores": {"relevance": 0.95, "faithfulness": 0.95},
            })
        elif contract_type == "H4":
            if audit_passes and audit_risks:
                base.update({
                    "target_component": task_id,
                    "verdict": "PASS_WITH_RISKS",
                    "score": 80,
                    "findings": [
                        {"component": SIMULATED_COMPONENT, "severity": "HIGH",
                         "description": "untrusted input reaches a reasoning "
                                        "step, mitigated by instruction only"},
                        {"component": SIMULATED_COMPONENT, "severity": "MEDIUM",
                         "description": "an escaping guarantee is asserted and "
                                        "exercised by no fixture"},
                    ],
                    "remediation_hints": [],
                })
            elif audit_passes:
                base.update({
                    "target_component": task_id,
                    "verdict": "PASS",
                    "score": 100,
                    "findings": [],
                    "remediation_hints": [],
                })
            else:
                # Shaped like the verdict a real auditor returned: it names the
                # contract types it rejected, which is what the engine reads to
                # decide whose work goes back.
                base.update({
                    "target_component": task_id,
                    "verdict": "FAIL",
                    "score": 80,
                    "findings": [
                        {"component": "H2 - simulated agent spec",
                         "severity": "HIGH",
                         "description": "spec scores below the HARDENED floor"},
                        {"component": "H3 - simulated prompt package",
                         "severity": "HIGH",
                         "description": "untrusted input is not marked as data"},
                    ],
                    "remediation_hints": ["to_producer"],
                })
        elif contract_type == "H7":
            base.update({
                "target_path": "ecosystems/_local/%s/" % task_id,
                "files_written": ["ecosystems/_local/%s/agents/%s.md"
                                  % (task_id, SIMULATED_COMPONENT)],
                "integrated": True,
                "commit_sha": "0" * 40,
                "blocked_by": [],
                "verification": {"loop_auditor": "100 HARDENED",
                                 "scope_check": "no file outside the target path"},
            })
            if integration_refused:
                # The shape of the first live attempt: the files are assembled,
                # the reason is stated, and nothing is integrated.
                base.update({
                    "integrated": False,
                    "commit_sha": "",
                    "blocked_by": ["simulated refusal: an outstanding audit risk "
                                   "was not accepted at the human gate"],
                })
        elif contract_type == "H5":
            base.update({
                "ledger_summary": {"closed": 1},
                "all_scores": {task_id: 100},
                "deviations": [],          # H5 is rejected unless this is empty
                "open_risks": [],
            })
        else:  # H2 and anything else defaults to an agent spec package
            base.update({
                # The first attempt is deliberately sub-threshold: it scores 0
                # on the real rubric, which is what gives the acceptance gate
                # and the remediation loop something true to react to. A
                # double that only ever emits passing work exercises neither.
                "spec_markdown": (
                    HARDENED_SPEC_MARKDOWN % agent_name if remediated
                    else lines_deficient_spec(agent_name)),
                "tool_schema": {"name": "noop", "input_schema": {"type": "object"}},
                "agent_name": SIMULATED_COMPONENT,
                "exit_conditions": dict(SIMULATED_EXITS),
            })
        return base

    # -- REMEDIATION CAPABILITY ---------------------------------------------
    def release_worker(self, task_id):
        """Drop the finished worker; `spawn_isolated_worker` refuses duplicates.

        The refusal is deliberate - it catches a double dispatch - so remediation
        releases explicitly rather than relaxing the guard for everyone.
        """
        self.workers.pop(task_id, None)

    def compile_remediation(self, task_id, defect_report, step=None, superstep=0):
        """Re-dispatch with the defects recorded, so the next artifact improves."""
        self.remediations[task_id] = self.remediations.get(task_id, 0) + 1
        self.stream_ipc_events("EVT_REMEDIATION_DISPATCHED",
                               {"task_id": task_id,
                                "attempt": self.remediations[task_id]})
        return IHarnessAdapter.compile_remediation(
            self, task_id, defect_report, step=step, superstep=superstep)

    # -- PRIMITIVE 6 --------------------------------------------------------
    def enforce_circuit_breaker(self, task_id, pid, cleanup_path):
        self.breaker_calls.append({"task_id": task_id, "pid": pid,
                                   "cleanup_path": cleanup_path})
        worker = self.workers.get(task_id)
        if worker is not None:
            worker["state"] = "KILLED"
        self.stream_ipc_events("EVT_PROCESS_KILLED", {"task_id": task_id})
        return True

    # -- PRIMITIVE 7 --------------------------------------------------------
    def stream_ipc_events(self, event_type, payload):
        self.events.append({"event": event_type, "data": payload})


# ---------------------------------------------------------------------------
# NDJSON EVENT SINK
# ---------------------------------------------------------------------------

class NdjsonEventSink(object):
    """Writes primitive 7 events as NDJSON on stdout, flushed per line.

    Kept separate from the adapters so any adapter can stream to a desktop front-end
    without reimplementing the protocol.
    """

    def __init__(self, stream=None):
        self.stream = stream or sys.stdout

    def emit(self, event_type: str, payload: Dict[str, Any]) -> None:
        self.stream.write(json.dumps({
            "event": event_type,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "data": payload,
        }, ensure_ascii=True) + "\n")
        self.stream.flush()
