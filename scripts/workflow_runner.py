#!/usr/bin/env python3
"""
scripts/workflow_runner.py
==========================
Deterministic Workflow Dispatcher, Two-Phase Staging & Substep Feedback Controller.
Standard Library Only (Python 3.8+). Zero external dependencies.
Architecture: Bulk Synchronous Parallel (BSP) with SQLite WAL ACID State Machine.
"""

import argparse
import collections
import copy
import hashlib
import json
import os
import random
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional, Set, Tuple

# Sibling module. Held apart from this runtime so `bsp_engine` can import the
# evaluator-optimizer decision logic without dragging 74 KB of DAG, SQLite
# persistence and harness adapters behind it.
from audit_feedback import (AuditFeedbackController, DEFAULT_MAX_ATTEMPTS,
                            OscillationDetector)
# Shared contract readers. Staging and the acceptance gate must agree on what a
# payload field means; they did not, and each rejected work the other accepted.
import contract_verifier

# ---------------------------------------------------------------------------
# CONSTANTS AND CANONICAL CONTRACTS
# ---------------------------------------------------------------------------
CANONICAL_EXIT_CONDITIONS = {
    "max_iterations", "no_progress", "oscillation",
    "budget", "success_predicate", "escalation_trigger"
}

CONTRACT_SCHEMAS = {
    # budget_unit is required because a budget in a unit nobody meters can never
    # fire: the full live run declared 20 "tool_calls", which the engine cannot
    # count, and the team spent far more without any exit condition noticing.
    "H1": {"required": ["components", "budget_total", "budget_unit"]},
    "H2": {"required": ["agent_name", "spec_markdown", "tool_schema", "exit_conditions"]},
    "H3": {"required": ["agent_name", "system_prompt", "eval_set", "baseline_scores"]},
    "H4": {"required": ["target_component", "verdict", "score", "findings", "remediation_hints"]},
    "H4_DEFECT_REPORT": {"required": ["target_task", "verdict", "score", "defects"]},
    "H5": {"required": ["ledger_summary", "all_scores", "deviations", "open_risks"]},
    # H6 belongs to the deliverable compiler, a different subsystem; H7 is the
    # next free number in the orchestration contracts.
    "H7": {"required": ["target_path", "files_written", "integrated",
                        "blocked_by", "verification"]},
}

RE_JSON_BLOCK = re.compile(r"```json\s*(.*?)```", re.DOTALL)
RE_YAML_FRONTMATTER = re.compile(r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL)

# ---------------------------------------------------------------------------
# HUMAN GATE SUPPORT
#
# Implements documentation/delivery/fase-3-wave-1-gate-governance.md.
#
# Before this, the runner had no concept of approval: it handed gate steps to a
# harness adapter as ordinary work, so `manifest-gate` - whose description reads
# "HUMAN GATE: hard stop" - was dispatched to an agent to perform. Phase 3 audit
# finding P1.
# ---------------------------------------------------------------------------

EXIT_OK = 0
EXIT_ERROR = 1
# Halting on an unapproved gate is not a failure. It must be distinguishable from
# both success and error, or a CI wrapper reading it as failure gets patched to
# ignore it, which removes the gate. Governance spec section 7.
EXIT_AWAITING_APPROVAL = 2

# Bumped whenever the persisted schema changes. Version 2 adds AWAITING_APPROVAL to
# the execution_ledger CHECK constraint and introduces approval_log. Version 3 adds
# approval_log.binding_json, which records WHAT an approval covered: the reviewed
# contracts and the risks accepted one by one, not only a hash of them.
SCHEMA_VERSION = 3

#: An `inputs` entry naming a contract type rather than a repository file. On a
#: gate step, these are the contracts the human reviews and the approval binds.
CONTRACT_INPUT_RE = re.compile(r"^H[1-5](_|$)")

LEDGER_STATES = (
    "PENDING", "DISPATCHED", "RUNNING", "STAGED", "AUDITING",
    "AWAITING_APPROVAL", "SUCCEEDED", "FAILED", "ESCALATED",
)


class GateViolation(RuntimeError):
    """Raised when a gated step would be executed without approval."""


class ApprovalError(ValueError):
    """Raised when an approval record is malformed."""


class MigrationError(RuntimeError):
    """Raised when the schema cannot be migrated safely.

    The runner refuses to start rather than continuing on a stale schema. A gate
    that raises instead of blocking fails open, and a control that fails open is
    worse than no control because it is trusted.
    """


def step_requires_approval(step: Dict[str, Any]) -> bool:
    """True when a step must not run before a human decides."""
    return bool(step.get("requires_approval"))


def resolve_approved_step(step: Dict[str, Any]) -> str:
    """Ledger state a gated step takes once approved.

    The two gate patterns resolve differently, and conflating them is a real
    defect rather than a detail:

      - type "gate": a dedicated node with no work behind it. Approving it IS
        completing it, so it becomes SUCCEEDED.
      - any other type with requires_approval: the step is both the gate and the
        work. Approval only unblocks dispatch. Marking it SUCCEEDED would skip the
        irreversible work it guards while reporting success - team-development's
        `integrate` step would never integrate.

    Governance spec section 3.
    """
    return "SUCCEEDED" if step.get("type") == "gate" else "DISPATCHED"


def assert_no_gates(frontier: List[Dict[str, Any]]) -> None:
    """Guard every harness dispatch path.

    A gate that reaches a harness has already failed, whatever the harness then
    does with it. Governance spec section 5, conformance criterion C2.
    """
    gated = [s.get("id", "?") for s in frontier
             if step_requires_approval(s) and not s.get("_approved")]
    if gated:
        raise GateViolation(
            "refusing to compile a harness dispatch for steps awaiting human "
            "approval: %s. A gated step must be approved before it is dispatched."
            % ", ".join(gated))


def step_payload_sha256(step: Dict[str, Any]) -> str:
    """Hash of the step definition a human is asked to approve.

    An approval authorises specific content, not a step name. Without this
    binding a system can present one manifest for approval and execute another.
    Governance spec section 6.2.
    """
    canonical = json.dumps(step, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


_APPROVAL_LOG_DDL = """
    CREATE TABLE IF NOT EXISTS approval_log (
        approval_id             INTEGER PRIMARY KEY AUTOINCREMENT,
        task_id                 TEXT NOT NULL,
        workflow_name           TEXT NOT NULL,
        superstep               INTEGER NOT NULL DEFAULT 0,
        decision                TEXT NOT NULL CHECK (decision IN ('APPROVED','REJECTED')),
        approver                TEXT NOT NULL,
        rationale               TEXT,
        approved_payload_sha256 TEXT NOT NULL,
        requested_at            TIMESTAMP,
        decided_at              TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        binding_json            TEXT
    );
"""


def _ensure_approval_log(conn) -> None:
    """Create approval_log, or add the v3 column to one that predates it.

    Both writers use this one definition. The table used to be declared twice,
    here and in `StatePersistenceEngine._init_db`, and two declarations of one
    table are one edit away from disagreeing.

    ADD COLUMN is additive. No row is rewritten, and a legacy row reads NULL:
    an approval recorded before bindings existed, which binds nothing beyond
    its hash. No backup is taken, because nothing that exists is changed.
    """
    conn.execute(_APPROVAL_LOG_DDL)
    columns = {row[1] for row in conn.execute("PRAGMA table_info(approval_log);")}
    if "binding_json" not in columns:
        conn.execute("ALTER TABLE approval_log ADD COLUMN binding_json TEXT;")


def _approval_conn(db_path: str):
    conn = sqlite3.connect(db_path, timeout=5.0)
    _ensure_approval_log(conn)
    conn.commit()
    return conn


def _validate_decision_fields(task_id: str, decision: str, approver: str,
                              rationale: Optional[str]) -> str:
    """The rules every recorded decision obeys, checked before anything is written.

    Shared by `record_approval` and `prepare_gate_decision`. A batch used to be
    checked here only while it was being written, so a batch that approved one
    gate and rejected another without a rationale recorded the approval, then
    refused the rejection. That is half a batch in the ledger.
    """
    decision = (decision or "").strip().upper()
    if decision not in ("APPROVED", "REJECTED"):
        raise ApprovalError("decision must be APPROVED or REJECTED, got %r" % decision)
    if not (approver or "").strip():
        raise ApprovalError(
            "an approval requires a named approver; anonymous approval is refused")
    if decision == "REJECTED" and not (rationale or "").strip():
        raise ApprovalError("a REJECTED decision requires a rationale")
    if not (task_id or "").strip():
        raise ApprovalError("task_id is required")
    return decision


def record_approval(task_id: str, decision: str, approver: str,
                    rationale: Optional[str] = None,
                    workflow_name: str = "",
                    payload_sha256: str = "",
                    superstep: int = 0,
                    db_path: str = ".workflow_state.db",
                    binding: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Record one human decision on one gated step.

    Validation happens before the database is touched, so a malformed call leaves
    no trace. Rules, from governance spec 6.3:

      - a named approver is mandatory; anonymous approval is refused
      - REJECTED requires a rationale
      - the log is append-only; a changed decision is a new row, latest governs
      - one decision authorises one task in one workflow; there is no blanket
        approval and no session-wide consent

    `binding` is what the decision covered: the contracts the gate showed and
    the risks accepted one by one. Build it with `prepare_gate_decision`, which
    also computes `payload_sha256` over the same material.
    """
    decision = _validate_decision_fields(task_id, decision, approver, rationale)
    binding_json = (json.dumps(binding, sort_keys=True, ensure_ascii=True)
                    if binding is not None else None)

    conn = _approval_conn(db_path)
    try:
        conn.execute(
            "INSERT INTO approval_log (task_id, workflow_name, superstep, decision, "
            "approver, rationale, approved_payload_sha256, requested_at, "
            "binding_json) VALUES (?,?,?,?,?,?,?,CURRENT_TIMESTAMP,?);",
            (task_id, workflow_name, superstep, decision, approver.strip(),
             rationale, payload_sha256, binding_json))
        conn.commit()
    finally:
        conn.close()
    return {"task_id": task_id, "decision": decision, "approver": approver.strip(),
            "approved_payload_sha256": payload_sha256,
            "accepted_risks": list((binding or {}).get("accepted_risks") or [])}


def latest_approval(task_id: str, db_path: str = ".workflow_state.db"
                    ) -> Optional[Dict[str, Any]]:
    """Most recent decision for a task, or None. Append-only log, latest governs."""
    try:
        conn = sqlite3.connect("file:%s?mode=ro" % db_path, uri=True, timeout=5.0)
    except sqlite3.Error:
        return None
    query = ("SELECT decision, approver, rationale, approved_payload_sha256, "
             "decided_at, %s FROM approval_log WHERE task_id=? "
             "ORDER BY approval_id DESC LIMIT 1;")
    try:
        try:
            row = conn.execute(query % "binding_json", (task_id,)).fetchone()
        except sqlite3.OperationalError:
            # A ledger from before schema v3, opened read-only, cannot be
            # migrated here. Its approvals exist; they just bind no contracts.
            row = conn.execute(query % "NULL", (task_id,)).fetchone()
    except sqlite3.Error:
        return None
    finally:
        conn.close()
    if not row:
        return None
    binding = None
    if row[5]:
        try:
            binding = json.loads(row[5])
        except ValueError:
            binding = None
    return {"decision": row[0], "approver": row[1], "rationale": row[2],
            "approved_payload_sha256": row[3], "decided_at": row[4],
            "binding": binding}


def approval_is_valid(task_id: str, current_payload_sha256: str,
                      db_path: str = ".workflow_state.db") -> bool:
    """True only if an APPROVED decision exists AND still matches the content.

    If the step definition changed after approval, the approval is void and the
    step returns to AWAITING_APPROVAL. Conformance criterion C6.
    """
    record = latest_approval(task_id, db_path)
    if not record or record["decision"] != "APPROVED":
        return False
    return record["approved_payload_sha256"] == current_payload_sha256


def reviewed_contract_types(step: Dict[str, Any]) -> List[str]:
    """Contract types a gate step shows the human, taken from its `inputs`."""
    return [str(i) for i in (step.get("inputs") or [])
            if CONTRACT_INPUT_RE.match(str(i))]


def _short_contract_type(contract_type: Any) -> str:
    return str(contract_type or "").split("_")[0].upper()


def _contract_sha256(contract: Dict[str, Any]) -> str:
    """The committed checksum, or the same hash recomputed from the payload.

    Staging hashes `json.dumps(payload, sort_keys=True, ensure_ascii=True)`, and a
    parsed payload re-serialised that way is byte-identical, so the fallback
    agrees with the stored checksum whenever both exist.
    """
    stored = str(contract.get("sha256") or "").strip()
    if stored:
        return stored
    raw = json.dumps(contract.get("payload") or {}, sort_keys=True,
                     ensure_ascii=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def approval_material(step: Dict[str, Any], persistence=None) -> Dict[str, Any]:
    """What a human decides on at a gate: the step plus the contracts it reviews.

    Governance spec 6.2 defines the binding hash as "the step definition plus
    the manifest or artifact under review". The implementation hashed the step
    definition only. Measured on the full live run: the manifest-gate approval
    carried hash a63f36... while the inventory it approved had checksum
    f86ed7... Nothing in the ledger said which inventory had been approved, and
    a regenerated one would have ridden on the old signature.

    The reviewed contracts are the ones the step declares in `inputs`, resolved
    exactly as the engine resolves them before dispatch. The human signs what
    the step will receive. A gate that reviews no contract keeps its old hash, so
    approvals recorded for such a gate before this change stay valid.

    Every HIGH and MEDIUM finding of a reviewed audit verdict appears in `risks`,
    keyed `<contract_id>:<risk_id>`. Approving the gate means accepting each one.
    """
    step_sha = step_payload_sha256(step)
    material = {"sha256": step_sha, "step_sha256": step_sha,
                "reviewed_contracts": [], "missing": [], "risks": []}
    wanted = reviewed_contract_types(step)
    if not wanted:
        return material

    contracts = []
    if persistence is not None:
        contracts = persistence.get_committed_contracts(wanted)
    present = {_short_contract_type(c.get("contract_type")) for c in contracts}
    material["missing"] = sorted({_short_contract_type(w) for w in wanted} - present)

    reviewed = sorted(
        ({"contract_id": str(c.get("contract_id") or ""),
          "contract_type": str(c.get("contract_type") or ""),
          "producer_task": str(c.get("producer_task") or ""),
          "sha256": _contract_sha256(c)} for c in contracts),
        key=lambda r: r["contract_id"])
    material["reviewed_contracts"] = reviewed

    risks = []
    for contract in contracts:
        if _short_contract_type(contract.get("contract_type")) != "H4":
            continue
        contract_id = str(contract.get("contract_id") or "")
        for risk in contract_verifier.outstanding_risks(contract.get("payload") or {}):
            entry = dict(risk)
            entry["contract_id"] = contract_id
            entry["key"] = "%s:%s" % (contract_id, risk["risk_id"])
            risks.append(entry)
    material["risks"] = risks

    canonical = json.dumps(
        {"step_sha256": step_sha,
         "reviewed_contracts": [[r["contract_id"], r["sha256"]] for r in reviewed]},
        sort_keys=True, ensure_ascii=True)
    material["sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return material


def risk_label(material: Dict[str, Any], risk: Dict[str, Any]) -> str:
    """The shortest id that names this risk without ambiguity."""
    same = [r for r in material.get("risks") or [] if r["risk_id"] == risk["risk_id"]]
    return risk["risk_id"] if len(same) == 1 else risk["key"]


def resolve_accepted_risks(material: Dict[str, Any],
                           tokens) -> Tuple[List[str], List[str], List[str]]:
    """Map the ids a human typed to the risks they name.

    A token matches a risk's full key, `<contract_id>:<risk_id>`. It can also
    match a bare id when only one reviewed verdict uses that id. Returns
    (keys, unmatched, ambiguous). Keys are in first-seen order and have no
    duplicates.
    """
    risks = material.get("risks") or []
    by_key = {r["key"]: r for r in risks}
    by_bare = {}
    for r in risks:
        by_bare.setdefault(r["risk_id"], []).append(r["key"])
    keys, unmatched, ambiguous = [], [], []
    for token in tokens or []:
        token = str(token).strip()
        if not token:
            continue
        if token in by_key:
            key = token
        elif len(by_bare.get(token, [])) == 1:
            key = by_bare[token][0]
        elif token in by_bare:
            ambiguous.append(token)
            continue
        else:
            unmatched.append(token)
            continue
        if key not in keys:
            keys.append(key)
    return keys, unmatched, ambiguous


def risk_coverage(material: Dict[str, Any], accepted_keys) -> Dict[str, Any]:
    """Which reviewed risks a decision accepted, computed rather than asked.

    The integrate step used to be told to proceed only if its open risks "were
    accepted at the human gate", and to work that out on its own. It had no
    access to the gate. Coverage is a set difference, and code answers it.
    """
    accepted = set(accepted_keys or ())
    risks = material.get("risks") or []
    return {"total": len(risks),
            "accepted": [r["key"] for r in risks if r["key"] in accepted],
            "outstanding": [r["key"] for r in risks if r["key"] not in accepted],
            "all_accepted": all(r["key"] in accepted for r in risks)}


def prepare_gate_decision(dag, task_id: str, decision: str, approver: str,
                          rationale: Optional[str] = None,
                          accepted_risks=None, persistence=None,
                          strict_tokens: bool = True) -> Dict[str, Any]:
    """Validate one gate decision and compute what it binds, writing nothing.

    Kept apart from recording, so a batch can be checked in full before any of it
    lands. Refused:

      - a decision on a gate whose reviewed contracts do not exist yet. An
        approval covers what the human saw, and approving an inventory before
        it exists is blanket consent to whatever inventory arrives later. Spec
        6.2 exists to rule that out;
      - an approval that does not accept, by id, every outstanding risk of the
        audit verdicts the gate reviews;
      - risk ids that match nothing, or more than one risk.
    """
    step = dag.steps.get(task_id)
    if step is None:
        raise ApprovalError("unknown step '%s' in workflow '%s'" % (task_id, dag.name))
    if not step_requires_approval(step):
        raise ApprovalError("step '%s' does not require approval" % task_id)
    decision = _validate_decision_fields(task_id, decision, approver, rationale)

    material = approval_material(step, persistence)
    if material["missing"]:
        raise ApprovalError(
            "cannot record a decision on '%s': it reviews %s, and none has been "
            "committed yet. A decision covers what was seen, and there is nothing "
            "to see." % (task_id, ", ".join(material["missing"])))

    tokens = [str(t).strip() for t in (accepted_risks or []) if str(t).strip()]
    if decision == "REJECTED" and tokens:
        raise ApprovalError(
            "'%s': risks are accepted by approving, not by rejecting; drop "
            "--accept-risk or approve instead" % task_id)
    keys, unmatched, ambiguous = resolve_accepted_risks(material, tokens)
    if ambiguous:
        raise ApprovalError(
            "'%s': risk id(s) %s match more than one reviewed verdict; use the "
            "full key, <contract_id>:<risk_id>" % (task_id, ", ".join(ambiguous)))
    if strict_tokens and unmatched:
        raise ApprovalError(
            "'%s': unknown risk id(s) %s; --list-gates shows the ids this gate "
            "carries" % (task_id, ", ".join(unmatched)))

    if decision == "APPROVED":
        coverage = risk_coverage(material, keys)
        if not coverage["all_accepted"]:
            by_key = {r["key"]: r for r in material["risks"]}
            missing = ["%s (%s, %s)" % (risk_label(material, by_key[k]),
                                        by_key[k]["severity"],
                                        by_key[k]["component"] or "unspecified")
                       for k in coverage["outstanding"]]
            raise ApprovalError(
                "approving '%s' means accepting every outstanding audit risk it "
                "reviews, one by one. Not accepted: %s. Pass --accept-risk <id> "
                "for each, or --reject with a rationale."
                % (task_id, "; ".join(missing)))

    binding = {
        "version": 1,
        "step_sha256": material["step_sha256"],
        "reviewed_contracts": material["reviewed_contracts"],
        "risks_reviewed": [r["key"] for r in material["risks"]],
        "accepted_risks": keys if decision == "APPROVED" else [],
    }
    return {"task_id": task_id, "decision": decision, "approver": approver,
            "rationale": rationale, "workflow_name": dag.name,
            "payload_sha256": material["sha256"], "binding": binding,
            "material": material, "unmatched_tokens": unmatched}


def record_prepared_decision(prepared: Dict[str, Any],
                             db_path: str = ".workflow_state.db") -> Dict[str, Any]:
    """Write a decision that `prepare_gate_decision` validated."""
    return record_approval(
        task_id=prepared["task_id"], decision=prepared["decision"],
        approver=prepared["approver"], rationale=prepared["rationale"],
        workflow_name=prepared["workflow_name"],
        payload_sha256=prepared["payload_sha256"], db_path=db_path,
        binding=prepared["binding"])


def decide_gate(dag, task_id: str, decision: str, approver: str,
                rationale: Optional[str] = None, accepted_risks=None,
                db_path: str = ".workflow_state.db",
                persistence=None) -> Dict[str, Any]:
    """Validate and record one decision: the single path for front-ends."""
    return record_prepared_decision(
        prepare_gate_decision(dag, task_id, decision, approver, rationale,
                              accepted_risks=accepted_risks,
                              persistence=persistence), db_path)


def valid_approval(step: Dict[str, Any], db_path: str = ".workflow_state.db",
                   persistence=None) -> Optional[Dict[str, Any]]:
    """The approval authorising this step now, as a decision record, or None.

    Valid means three things. The latest decision is APPROVED. Its hash still
    matches the step plus the contracts it reviews, as they stand now. And every
    outstanding risk among those contracts was accepted by id. An approval
    recorded before bindings existed accepted no risk by id, so it still covers
    a gate that reviews none and fails closed on one that does.
    """
    record = latest_approval(step.get("id", ""), db_path)
    if not record or record.get("decision") != "APPROVED":
        return None
    material = approval_material(step, persistence)
    if material["missing"]:
        return None
    if record.get("approved_payload_sha256") != material["sha256"]:
        return None
    accepted = set((record.get("binding") or {}).get("accepted_risks") or ())
    if not risk_coverage(material, accepted)["all_accepted"]:
        return None
    return {
        "gate": step.get("id"),
        "decision": record.get("decision"),
        "approver": record.get("approver"),
        "decided_at": record.get("decided_at"),
        "rationale": record.get("rationale") or "",
        "approved_payload_sha256": record.get("approved_payload_sha256"),
        "reviewed_contracts": material["reviewed_contracts"],
        "risks": [dict(r, accepted=r["key"] in accepted) for r in material["risks"]],
        "all_risks_accepted": True,
    }


class ApprovalSource(object):
    """Approvals as they stand now, read by the engine at dispatch time.

    The engine used to receive `approved` once, before its first superstep. When
    an audit reopened producers during a run, they committed a new H2, H3 and H4,
    and the self-gated `integrate` step would still have been dispatched on an
    approval given over the old ones. Spec 6.2 checks the hash "at dispatch
    time". This object is what lets the engine do that.
    """

    def __init__(self, db_path: str, persistence=None):
        self.db_path = db_path
        self.persistence = persistence

    def valid_record(self, step: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        return valid_approval(step, self.db_path, self.persistence)


def approved_task_ids(dag, db_path: str = ".workflow_state.db",
                      persistence=None) -> Set[str]:
    """Gated steps whose approval still covers what they review."""
    if persistence is None and not os.path.exists(db_path):
        return set()
    own = None
    if persistence is None and any(
            reviewed_contract_types(s) for s in dag.steps.values()
            if step_requires_approval(s)):
        own = persistence = StatePersistenceEngine(db_path)
    try:
        return {sid for sid, step in dag.steps.items()
                if step_requires_approval(step)
                and valid_approval(step, db_path, persistence)}
    finally:
        if own is not None:
            own.close()


def console_safe(text: Any) -> str:
    """Ledger text, made safe to print.

    Contract payloads are written by agents and may contain any character. C4
    forbids non-ASCII on stdout and stderr: under cp1252 it either crashes the
    process or comes out as mojibake.
    """
    return str(text).encode("ascii", "replace").decode("ascii")


def describe_gate(step: Dict[str, Any], persistence=None) -> Dict[str, Any]:
    """What `--list-gates`, the halt report and the IPC front-end show a human.

    One description serves all three, so the ids a human reads are the ids the
    approval code accepts.
    """
    material = approval_material(step, persistence)
    return {
        "id": step.get("id"),
        "type": step.get("type"),
        "irreversible": bool(step.get("irreversible")),
        "description": step.get("description", ""),
        "payload_sha256": material["sha256"],
        "reviewed_contracts": material["reviewed_contracts"],
        "missing": material["missing"],
        "risks": [dict(r, label=risk_label(material, r)) for r in material["risks"]],
    }

# ---------------------------------------------------------------------------
# TYPED CONTRACT VALIDATOR
# ---------------------------------------------------------------------------
class ContractValidator:
    """Validate typed H1-H5 contracts against the deterministic quality rules."""
    @staticmethod
    def validate(contract_type: str, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        errors = []
        schema = CONTRACT_SCHEMAS.get(contract_type)
        if not schema:
            return False, [f"Unknown or unregistered contract: '{contract_type}'"]
        
        # An H2 may carry its fields at the top level (one component) or inside a
        # `components` list (several). One step can own several agents, and the
        # envelope is one per task because staged_artifacts keys on task_id.
        h2_components = (contract_verifier.spec_components(data)
                         if contract_type == "H2" else None)
        h2_packaged = (contract_type == "H2"
                       and isinstance(data.get("components"), list)
                       and data.get("components"))

        for key in schema["required"]:
            if h2_packaged:
                continue
            if key not in data or data[key] is None or data[key] == "":
                errors.append(f"Required field missing or null: '{key}' in contract {contract_type}")

        if h2_packaged:
            for index, component in enumerate(data["components"], 1):
                if not isinstance(component, dict):
                    errors.append(f"H2 component #{index} is not an object.")
                    continue
                label = component.get("agent_name") or f"#{index}"
                for key in schema["required"]:
                    if key == "components":
                        continue
                    value = component.get(key)
                    if value is None or value == "":
                        errors.append(
                            f"H2 component '{label}' is missing required field '{key}'.")
        
        if contract_type == "H1" and "components" in data:
            comps = data["components"]
            if not isinstance(comps, list) or len(comps) == 0:
                errors.append("H1 'components' must be a non-empty list of specifications.")
            else:
                for idx, c in enumerate(comps):
                    if not isinstance(c, dict):
                        errors.append(f"H1 componente #{idx} no es un objeto JSON.")
                        continue
                    if not c.get("assigned_role"):
                        errors.append(f"H1 componente '{c.get('id', idx)}' carece de 'assigned_role'.")
                    if not c.get("acceptance_criteria"):
                        errors.append(f"H1 componente '{c.get('id', idx)}' carece de 'acceptance_criteria'.")

        if contract_type == "H2":
            sources = ([(c.get("agent_name") or f"#{i}", c.get("exit_conditions"))
                        for i, c in enumerate(data.get("components") or [], 1)
                        if isinstance(c, dict)]
                       if h2_packaged else
                       ([("", data["exit_conditions"])] if "exit_conditions" in data
                        else []))
            for label, ec in sources:
                where = f"H2 component '{label}'" if label else "H2"
                if not isinstance(ec, dict):
                    errors.append(f"{where} 'exit_conditions' must be a dictionary of conditions.")
                    continue
                missing = CANONICAL_EXIT_CONDITIONS - set(ec.keys())
                if missing:
                    errors.append(f"{where} is missing canonical exit conditions: {sorted(list(missing))}")
                for cond, val in ec.items():
                    if not str(val).strip():
                        errors.append(f"{where} exit condition '{cond}' holds an empty value.")
                
        if contract_type == "H3" and "baseline_scores" in data:
            scores = data["baseline_scores"]
            if not isinstance(scores, dict):
                errors.append("H3 'baseline_scores' must be a dictionary.")
            else:
                # Shared with the acceptance gate, deliberately. This used to do
                # its own flat `scores.get("relevance")`, so a nested payload -
                # which is what a live agent returned, with every value between
                # 0.88 and 0.93 - read 0.0 and was rejected for being below a
                # floor it cleared comfortably.
                groups = contract_verifier.baseline_score_groups(scores)
                if not groups:
                    errors.append("H3 'baseline_scores' reports no metrics.")
                for label, entry in groups:
                    for metric in ("relevance", "faithfulness"):
                        value = entry.get(metric)
                        if not isinstance(value, (int, float)):
                            errors.append(
                                "H3 '%s' reports no numeric %s." % (label, metric))
                        elif value < 0.85:
                            errors.append(
                                "H3 '%s' %s = %s, below the 0.85 acceptance "
                                "threshold." % (label, metric, value))
                
        if contract_type == "H4" and "verdict" in data:
            # The allowed set is imported, not restated. Written out here as
            # ("PASS", "FAIL") it went stale the moment PASS_WITH_RISKS was
            # added to the acceptance gate: the auditor returned the new verdict,
            # the gate approved it, and staging rejected it one step earlier for
            # not being one of two values. Fifth time two readers of one contract
            # field have disagreed in this codebase; the cure is one definition,
            # not a matching edit.
            if data["verdict"] not in contract_verifier.VALID_H4_VERDICTS:
                errors.append("H4 verdict must be one of %s."
                              % ", ".join(sorted(contract_verifier.VALID_H4_VERDICTS)))

        if contract_type == "H4_DEFECT_REPORT":
            defects = data.get("defects", [])
            if not isinstance(defects, list) or len(defects) == 0:
                errors.append("H4_DEFECT_REPORT requires at least one defect listed in 'defects'.")
            else:
                for idx, d in enumerate(defects):
                    if not isinstance(d, dict):
                        errors.append(f"Defecto #{idx} no es un objeto JSON.")
                        continue
                    for dfield in ("defect_id", "severity", "category", "actionable_remediation"):
                        if not d.get(dfield):
                            errors.append(f"Defect #{idx} is missing the required field '{dfield}'.")

        if contract_type == "H5" and data.get("deviations") != []:
            errors.append("H5 'deviations' must be exactly an empty list [] to certify closure.")
            
        return (len(errors) == 0), errors

# ---------------------------------------------------------------------------
# DIRECTED ACYCLIC GRAPH ENGINE (TOPOLOGICAL DAG)
# ---------------------------------------------------------------------------
class WorkflowDAG:
    """Hold the workflow topology and compute the BSP frontier."""
    def __init__(self, content: str):
        match = RE_JSON_BLOCK.search(content)
        raw_json = match.group(1) if match else content
        self.data = json.loads(raw_json)
        self.name = self.data.get("name", "unnamed_workflow")
        self.steps = {s["id"]: s for s in self.data.get("steps", [])}
        self._validate_acyclic()

    def _validate_acyclic(self):
        """Verify the graph is acyclic using Kahn's algorithm (rule R5)."""
        in_degree = {sid: 0 for sid in self.steps}
        adj = collections.defaultdict(list)
        for sid, step in self.steps.items():
            for dep in step.get("depends_on", []):
                if dep not in self.steps:
                    raise ValueError(f"Paso '{sid}' depends on non-existent step '{dep}'")
                adj[dep].append(sid)
                in_degree[sid] += 1
        
        q = collections.deque([s for s, d in in_degree.items() if d == 0])
        visited = 0
        while q:
            n = q.popleft()
            visited += 1
            for neighbor in adj[n]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    q.append(neighbor)
        if visited != len(self.steps):
            raise ValueError("Cycle detected in the workflow graph (rule R5 violation).")

    def get_frontier(self, completed: Set[str],
                     approved: Optional[Set[str]] = None
                     ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """Split the topological frontier into dispatchable work and pending gates.

        Returns (dispatchable, awaiting_approval).

        This is the single chokepoint: every dispatch in the system originates
        here, which is why the gate is enforced here and not in each caller.

        A step whose dependencies are met but whose approval is absent goes to
        `awaiting_approval` and must never be handed to a harness. Blocking its
        dependents needs no new mechanism: an unapproved gate is simply not in
        `completed`, so depends_on withholds them exactly as it already does for
        incomplete work.

        Governance spec section 5, conformance criterion C1.
        """
        approved = approved or set()
        dispatchable: List[Dict[str, Any]] = []
        awaiting: List[Dict[str, Any]] = []
        for sid, step in sorted(self.steps.items()):
            if sid in completed:
                continue
            deps = set(step.get("depends_on", []))
            if not deps.issubset(completed):
                continue
            if step_requires_approval(step) and sid not in approved:
                awaiting.append(step)
            else:
                dispatchable.append(step)
        return dispatchable, awaiting

# ---------------------------------------------------------------------------
# TRANSACTIONAL PERSISTENCE ENGINE, SQLITE WAL (ACID)
# ---------------------------------------------------------------------------
class StatePersistenceEngine:
    """Transactional SQLite WAL persistence engine with two-phase staging."""
    def __init__(self, db_path: str = ".workflow_state.db"):
        import sqlite3
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, timeout=5.0)
        self.conn.isolation_level = None  # Autocommit manual para control de BEGIN IMMEDIATE
        self._init_db()

    def _init_db(self):
        cur = self.conn.cursor()
        cur.execute("PRAGMA journal_mode = WAL;")
        cur.execute("PRAGMA busy_timeout = 5000;")
        cur.execute("PRAGMA synchronous = NORMAL;")
        cur.execute("PRAGMA foreign_keys = ON;")
        
        cur.execute("""
            CREATE TABLE IF NOT EXISTS execution_ledger (
                task_id TEXT PRIMARY KEY,
                workflow_name TEXT NOT NULL,
                superstep INTEGER NOT NULL,
                concurrency_group TEXT,
                -- States come from LEDGER_STATES so a new database is born at the
                -- current schema version. Hardcoding the old list here made every
                -- fresh database immediately trigger a rebuild-and-backup migration
                -- against itself, writing a .bak for an empty ledger.
                state TEXT NOT NULL CHECK (
                    state IN (%(states)s)
                ),
                attempt_count INTEGER NOT NULL DEFAULT 0,
                artifact_hash TEXT,
                error_summary TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """ % {"states": ", ".join("'%s'" % st for st in LEDGER_STATES)})

        cur.execute("""
            CREATE TABLE IF NOT EXISTS staged_artifacts (
                task_id TEXT PRIMARY KEY,
                superstep INTEGER NOT NULL,
                contract_type TEXT NOT NULL,
                raw_payload TEXT NOT NULL,
                validation_state TEXT NOT NULL CHECK (
                    validation_state IN ('STAGED', 'VALIDATED', 'REJECTED', 'STALE')
                ),
                error_report TEXT,
                staged_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES execution_ledger(task_id) ON DELETE CASCADE
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS committed_contracts (
                contract_id TEXT PRIMARY KEY,
                superstep INTEGER NOT NULL,
                contract_type TEXT NOT NULL,
                producer_task TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                sha256_checksum TEXT NOT NULL,
                promoted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (producer_task) REFERENCES execution_ledger(task_id)
            );
        """)

        cur.execute("""
            CREATE TABLE IF NOT EXISTS audit_feedback_log (
                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id TEXT NOT NULL,
                attempt INTEGER NOT NULL,
                verdict TEXT NOT NULL CHECK (verdict IN ('PASS', 'FAIL')),
                score INTEGER NOT NULL,
                defect_report_json TEXT NOT NULL,
                payload_hash TEXT NOT NULL,
                remediation_status TEXT NOT NULL CHECK (
                    remediation_status IN ('PENDING', 'RESOLVED', 'ESCALATED')
                ),
                latency_ms INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (task_id) REFERENCES execution_ledger(task_id) ON DELETE CASCADE
            );
        """)

        _ensure_approval_log(self.conn)
        cur.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL);")
        self.conn.commit()
        self._migrate_schema()

    def _migrate_schema(self):
        """Bring an existing database up to SCHEMA_VERSION, or refuse to run.

        CREATE TABLE IF NOT EXISTS never alters an existing table, so a database
        created before this change keeps the old CHECK constraint on
        execution_ledger.state. Writing AWAITING_APPROVAL into it would raise, and
        the gate would crash instead of blocking - a control that fails OPEN.

        SQLite cannot alter a CHECK constraint in place, so the table is rebuilt.
        This database is a forensic artifact, so the rebuild is bracketed by a
        timestamped file backup and a post-migration verification that every
        committed_contracts checksum is unchanged. Any mismatch aborts.

        Version 3 needs no rebuild. Its one change, approval_log.binding_json, is
        an additive column that `_ensure_approval_log` has already added by the
        time this runs, so moving from 2 to 3 only records the version.

        Governance spec section 8, conformance criterion C7.
        """
        cur = self.conn.cursor()
        row = cur.execute("SELECT version FROM schema_version LIMIT 1;").fetchone()
        current = row[0] if row else None

        if current == SCHEMA_VERSION:
            return
        if current is not None and current > SCHEMA_VERSION:
            raise MigrationError(
                "database schema version %d is newer than this runner supports (%d). "
                "Refusing to run rather than corrupt it." % (current, SCHEMA_VERSION))

        ddl = cur.execute(
            "SELECT sql FROM sqlite_master WHERE type='table' AND name='execution_ledger';"
        ).fetchone()
        needs_rebuild = bool(ddl) and "AWAITING_APPROVAL" not in (ddl[0] or "")

        if needs_rebuild:
            before = self._contract_checksums()
            counts_before = self._table_counts()
            backup = self._backup_database()

            try:
                cur.execute("PRAGMA foreign_keys = OFF;")
                cur.execute("BEGIN IMMEDIATE;")
                cur.execute("""
                    CREATE TABLE execution_ledger_v2 (
                        task_id TEXT PRIMARY KEY,
                        workflow_name TEXT NOT NULL,
                        superstep INTEGER NOT NULL,
                        concurrency_group TEXT,
                        state TEXT NOT NULL CHECK (state IN (%s)),
                        attempt_count INTEGER NOT NULL DEFAULT 0,
                        artifact_hash TEXT,
                        error_summary TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """ % ", ".join("'%s'" % s for s in LEDGER_STATES))
                cur.execute("INSERT INTO execution_ledger_v2 SELECT * FROM execution_ledger;")
                cur.execute("DROP TABLE execution_ledger;")
                cur.execute("ALTER TABLE execution_ledger_v2 RENAME TO execution_ledger;")
                self.conn.commit()
            except Exception as exc:
                self.conn.rollback()
                raise MigrationError(
                    "schema migration failed: %s. The database is unchanged; a backup "
                    "was written to %s. Refusing to continue on the old schema."
                    % (exc, backup))
            finally:
                cur.execute("PRAGMA foreign_keys = ON;")

            after = self._contract_checksums()
            counts_after = self._table_counts()
            if before != after:
                raise MigrationError(
                    "post-migration verification FAILED: committed_contracts checksums "
                    "changed (%d before, %d after). This database is forensic evidence. "
                    "Restore from %s." % (len(before), len(after), backup))
            if counts_before != counts_after:
                raise MigrationError(
                    "post-migration verification FAILED: row counts changed %r -> %r. "
                    "Restore from %s." % (counts_before, counts_after, backup))
            sys.stderr.write(
                "[MIGRATE] execution_ledger rebuilt for schema v%d. "
                "%d contract checksums verified intact. Backup: %s\n"
                % (SCHEMA_VERSION, len(after), backup))
            sys.stderr.flush()

        cur.execute("DELETE FROM schema_version;")
        cur.execute("INSERT INTO schema_version (version) VALUES (?);", (SCHEMA_VERSION,))
        self.conn.commit()

    def _contract_checksums(self) -> List[Tuple[str, str]]:
        try:
            return sorted(self.conn.execute(
                "SELECT contract_id, sha256_checksum FROM committed_contracts;").fetchall())
        except sqlite3.Error:
            return []

    def _table_counts(self) -> Dict[str, int]:
        counts = {}
        for table in ("execution_ledger", "staged_artifacts",
                      "committed_contracts", "audit_feedback_log"):
            try:
                counts[table] = self.conn.execute(
                    "SELECT COUNT(*) FROM %s;" % table).fetchone()[0]
            except sqlite3.Error:
                counts[table] = -1
        return counts

    def _backup_database(self) -> str:
        """Timestamped copy taken before any destructive schema change."""
        stamp = time.strftime("%Y%m%d-%H%M%S")
        target = "%s.pre-v%d-%s.bak" % (self.db_path, SCHEMA_VERSION, stamp)
        backup_conn = sqlite3.connect(target)
        try:
            self.conn.backup(backup_conn)
        finally:
            backup_conn.close()
        return target

    def register_tasks(self, workflow_name: str, superstep: int, tasks: List[Dict[str, Any]]):
        cur = self.conn.cursor()
        cur.execute("BEGIN IMMEDIATE;")
        try:
            for t in tasks:
                cur.execute("""
                    INSERT OR IGNORE INTO execution_ledger 
                    (task_id, workflow_name, superstep, concurrency_group, state)
                    VALUES (?, ?, ?, ?, 'PENDING');
                """, (t["id"], workflow_name, superstep, t.get("concurrency_group", "default")))
            cur.execute("COMMIT;")
        except Exception:
            cur.execute("ROLLBACK;")
            raise

    def stage_artifact(self, task_id: str, superstep: int, contract_type: str, payload: Dict[str, Any]) -> Tuple[bool, List[str]]:
        is_valid, errors = ContractValidator.validate(contract_type, payload)
        val_state = "VALIDATED" if is_valid else "REJECTED"
        err_json = json.dumps(errors) if errors else None
        raw_json = json.dumps(payload, sort_keys=True, ensure_ascii=True)
        sha = hashlib.sha256(raw_json.encode("utf-8")).hexdigest()

        cur = self.conn.cursor()
        cur.execute("BEGIN IMMEDIATE;")
        try:
            cur.execute("""
                INSERT OR REPLACE INTO staged_artifacts 
                (task_id, superstep, contract_type, raw_payload, validation_state, error_report)
                VALUES (?, ?, ?, ?, ?, ?);
            """, (task_id, superstep, contract_type, raw_json, val_state, err_json))

            new_state = "STAGED" if is_valid else "FAILED"
            cur.execute("""
                UPDATE execution_ledger 
                SET state = ?, artifact_hash = ?, error_summary = ?, updated_at = CURRENT_TIMESTAMP
                WHERE task_id = ?;
            """, (new_state, sha, err_json, task_id))
            cur.execute("COMMIT;")
        except Exception:
            cur.execute("ROLLBACK;")
            raise

        return is_valid, errors

    def mark_task_state(self, task_id: str, state: str,
                        error_summary: Optional[str] = None) -> None:
        """Record a terminal state for a task directly.

        commit_superstep only promotes tasks that staged an artifact, so a step
        that produces no typed contract - a read-only discovery phase, an approved
        gate - would never be written as complete and would be re-dispatched on
        every resume. Completion has to be persisted, not just held in memory.

        `error_summary`, when given, records why - an escalated task whose ledger
        row says only ESCALATED leaves the reader to reconstruct the reason.
        """
        cur = self.conn.cursor()
        if error_summary is None:
            cur.execute("UPDATE execution_ledger SET state=?, "
                        "updated_at=CURRENT_TIMESTAMP WHERE task_id=?;",
                        (state, task_id))
        else:
            cur.execute("UPDATE execution_ledger SET state=?, error_summary=?, "
                        "updated_at=CURRENT_TIMESTAMP WHERE task_id=?;",
                        (state, error_summary, task_id))
        self.conn.commit()

    def commit_superstep(self, superstep: int, task_ids: List[str]) -> bool:
        cur = self.conn.cursor()
        cur.execute("BEGIN IMMEDIATE;")
        try:
            placeholders = ",".join(["?"] * len(task_ids))
            cur.execute(f"""
                SELECT task_id, contract_type, raw_payload, validation_state 
                FROM staged_artifacts 
                WHERE superstep = ? AND task_id IN ({placeholders});
            """, [superstep] + task_ids)
            rows = cur.fetchall()

            if len(rows) != len(task_ids):
                cur.execute("ROLLBACK;")
                return False  # Tareas incompletas

            for r in rows:
                if r[3] != "VALIDATED":
                    cur.execute("ROLLBACK;")
                    return False  # Al menos una tarea rechazada o stale

            # Promote into committed_contracts atomically
            for tid, ctype, raw_json, _ in rows:
                sha = hashlib.sha256(raw_json.encode("utf-8")).hexdigest()
                cid = self._free_contract_id(cur, f"{ctype}_{tid}_{superstep}", sha)
                cur.execute("""
                    INSERT OR REPLACE INTO committed_contracts
                    (contract_id, superstep, contract_type, producer_task, payload_json, sha256_checksum)
                    VALUES (?, ?, ?, ?, ?, ?);
                """, (cid, superstep, ctype, tid, raw_json, sha))

                cur.execute("""
                    UPDATE execution_ledger 
                    SET state = 'SUCCEEDED', artifact_hash = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE task_id = ?;
                """, (sha, tid))

            # Clear the staging table for this superstep
            cur.execute(f"DELETE FROM staged_artifacts WHERE superstep = ? AND task_id IN ({placeholders});", [superstep] + task_ids)
            cur.execute("COMMIT;")
            return True
        except Exception:
            cur.execute("ROLLBACK;")
            raise

    @staticmethod
    def _free_contract_id(cur, contract_id: str, sha: str) -> str:
        """`contract_id`, or a suffixed one if that id already holds other content.

        Ids are `<type>_<task>_<superstep>`, and supersteps restart at 1 on every
        run. So a producer re-run in a later invocation received the id of its
        own previous contract, and `INSERT OR REPLACE` overwrote it. On the
        Phase 4 live run, the inventory a human had just rejected was replaced
        in place by its successor. The approval log still named its checksum,
        but the ledger no longer held the content that checksum was of.
        Identical content keeps the id, so re-committing a superstep stays
        idempotent.
        """
        base, candidate, suffix = contract_id, contract_id, 1
        while True:
            row = cur.execute("SELECT sha256_checksum FROM committed_contracts "
                              "WHERE contract_id = ?;", (candidate,)).fetchone()
            if row is None or row[0] == sha:
                return candidate
            suffix += 1
            candidate = "%s.%d" % (base, suffix)

    def log_audit_feedback(self, task_id: str, attempt: int, verdict: str, score: int, defect_report: dict, payload_hash: str, status: str = "PENDING"):
        cur = self.conn.cursor()
        cur.execute("BEGIN IMMEDIATE;")
        try:
            cur.execute("""
                INSERT INTO audit_feedback_log 
                (task_id, attempt, verdict, score, defect_report_json, payload_hash, remediation_status)
                VALUES (?, ?, ?, ?, ?, ?, ?);
            """, (task_id, attempt, verdict, score, json.dumps(defect_report), payload_hash, status))
            cur.execute("COMMIT;")
        except Exception:
            cur.execute("ROLLBACK;")
            raise

    def get_committed_contracts(self, contract_types=None,
                                current_only: bool = True) -> List[Dict[str, Any]]:
        """Committed contracts, optionally filtered by type.

        The engine needs this to hand a step the artifacts it consumes. Until it
        existed, a produced contract lived in this table and reached nobody: the
        security auditor ran after H2 and H3 were both committed, received only
        its own description, found the repository's own agents instead, and
        correctly refused to invent a scope rather than audit the wrong thing.

        `current_only` keeps the latest contract per producer and type. A
        remediated producer commits a new row under a new superstep. Every old
        version kept reaching consumers, so an auditor was handed two H2s for one
        agent, and an approval had to cover the risks of a superseded verdict.
        "Latest" means inserted last: `INSERT OR REPLACE` re-inserts, so rowid
        order is insertion order, which a timestamp with one-second resolution
        is not.
        """
        cur = self.conn.cursor()
        cur.execute("""
            SELECT contract_id, contract_type, producer_task, payload_json,
                   superstep, promoted_at, sha256_checksum
            FROM committed_contracts ORDER BY rowid ASC;""")
        wanted = ({str(t).split("_")[0].upper() for t in contract_types}
                  if contract_types else None)
        latest = collections.OrderedDict()
        for (contract_id, ctype, producer, payload, superstep,
             promoted_at, checksum) in cur.fetchall():
            short = str(ctype).split("_")[0].upper()
            if wanted and short not in wanted:
                continue
            try:
                parsed = json.loads(payload)
            except Exception:
                continue
            # The checksum travels with the payload so an approval can bind the
            # exact contract a step receives, not a contract of the same type.
            row = {"contract_id": contract_id, "contract_type": ctype,
                   "producer_task": producer, "payload": parsed,
                   "superstep": superstep, "promoted_at": promoted_at,
                   "sha256": checksum}
            key = (short, producer) if current_only else contract_id
            latest.pop(key, None)
            latest[key] = row
        return list(latest.values())

    def get_audit_history(self, task_id: str) -> List[Dict[str, Any]]:
        cur = self.conn.cursor()
        cur.execute("""
            -- Chronological, by insertion order. Ordering by `attempt` looked
            -- equivalent and was not: attempt numbers restart at 1 after an
            -- escalation, so a history of 1,2,3,1,1 sorted to 1,1,1,2,3 and the
            -- most recent escalation landed at the END. The cycle boundary is
            -- found by scanning back for that escalation, so it found nothing,
            -- every attempt was numbered 1, the cap never fired, and the loop
            -- ran until the dispatch budget stopped it. An unbounded loop is the
            -- one thing this repository refuses to ship, and a sort key put it
            -- there.
            SELECT attempt, verdict, score, payload_hash, remediation_status
            FROM audit_feedback_log
            WHERE task_id = ? ORDER BY feedback_id ASC;
        """, (task_id,))
        rows = cur.fetchall()
        return [
            {"attempt": r[0], "verdict": r[1], "score": r[2], "payload_hash": r[3], "status": r[4]}
            for r in rows
        ]

    def get_data_version(self) -> int:
        """O(1) cache-invalidation check with no read locks."""
        cur = self.conn.cursor()
        cur.execute("PRAGMA data_version;")
        row = cur.fetchone()
        return row[0] if row else 0

    def get_task_states(self, workflow_name: Optional[str] = None) -> Dict[str, str]:
        """task_id -> ledger state, for the tasks of one workflow or of all."""
        cur = self.conn.cursor()
        if workflow_name:
            cur.execute("SELECT task_id, state FROM execution_ledger "
                        "WHERE workflow_name = ?;", (workflow_name,))
        else:
            cur.execute("SELECT task_id, state FROM execution_ledger;")
        return {row[0]: row[1] for row in cur.fetchall()}

    def record_dispatches(self, task_ids: List[str]) -> None:
        """Count one dispatch against each task.

        This is what an engagement budget declared in dispatches meters. The
        count lives in the ledger, so it spans every run of the engagement
        rather than resetting with each process. `attempt_count` existed from
        the first schema and nothing ever wrote to it.
        """
        if not task_ids:
            return
        cur = self.conn.cursor()
        cur.executemany("UPDATE execution_ledger SET attempt_count = attempt_count + 1 "
                        "WHERE task_id = ?;", [(t,) for t in task_ids])
        self.conn.commit()

    def engagement_dispatches(self, workflow_name: str) -> int:
        """Dispatches spent so far by every task of this workflow, across runs."""
        row = self.conn.execute(
            "SELECT COALESCE(SUM(attempt_count), 0) FROM execution_ledger "
            "WHERE workflow_name = ?;", (workflow_name,)).fetchone()
        return int(row[0] or 0)

    def get_completed_tasks(self, workflow_name: Optional[str] = None) -> Set[str]:
        """Return the task_ids whose contracts were promoted successfully (SUCCEEDED)."""
        cur = self.conn.cursor()
        if workflow_name:
            cur.execute("""
                SELECT DISTINCT e.task_id 
                FROM execution_ledger e
                JOIN committed_contracts c ON e.task_id = c.producer_task
                WHERE e.workflow_name = ? AND e.state = 'SUCCEEDED';
            """, (workflow_name,))
        else:
            cur.execute("""
                SELECT DISTINCT e.task_id 
                FROM execution_ledger e
                JOIN committed_contracts c ON e.task_id = c.producer_task
                WHERE e.state = 'SUCCEEDED';
            """)
        return {row[0] for row in cur.fetchall()}

    @classmethod
    def load_completed_steps(cls, db_path: str, workflow_name: Optional[str] = None) -> Set[str]:
        """Static helper that loads completed steps without holding a connection open."""
        if not os.path.exists(db_path):
            return set()
        engine = cls(db_path)
        try:
            return engine.get_completed_tasks(workflow_name)
        finally:
            engine.close()

    def close(self):
        try:
            self.conn.close()
        except Exception:
            pass


# ---------------------------------------------------------------------------
# COGNITIVE FEEDBACK CONTROL
# ---------------------------------------------------------------------------
# `OscillationDetector` and `AuditFeedbackController` moved to
# `audit_feedback.py` (imported at the top of this module) so that
# `bsp_engine` can reach the decision logic without importing this runtime.
# The import re-exports both names; `run_ipc_ndjson` below still constructs
# the controller by name.

class WindowsJobObjectGuard:
    """Manage Windows Job Objects via kernel32 so child processes die atomically."""
    _job_handle = None

    @classmethod
    def get_or_create_job(cls):
        if os.name != "nt":
            return None
        if cls._job_handle is not None:
            return cls._job_handle
        try:
            import ctypes
            from ctypes import wintypes

            kernel32 = ctypes.windll.kernel32
            job = kernel32.CreateJobObjectW(None, None)
            if not job:
                return None

            class IO_COUNTERS(ctypes.Structure):
                _fields_ = [
                    ("ReadOperationCount", ctypes.c_uint64),
                    ("WriteOperationCount", ctypes.c_uint64),
                    ("OtherOperationCount", ctypes.c_uint64),
                    ("ReadTransferCount", ctypes.c_uint64),
                    ("WriteTransferCount", ctypes.c_uint64),
                    ("OtherTransferCount", ctypes.c_uint64),
                ]

            class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
                _fields_ = [
                    ("PerProcessUserTimeLimit", ctypes.c_int64),
                    ("PerJobUserTimeLimit", ctypes.c_int64),
                    ("LimitFlags", wintypes.DWORD),
                    ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t),
                    ("ActiveProcessLimit", wintypes.DWORD),
                    ("Affinity", ctypes.c_size_t),
                    ("PriorityClass", wintypes.DWORD),
                    ("SchedulingClass", wintypes.DWORD),
                ]

            class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
                _fields_ = [
                    ("BasicLimitInformation", JOBOBJECT_BASIC_LIMIT_INFORMATION),
                    ("IoInfo", IO_COUNTERS),
                    ("ProcessMemoryLimit", ctypes.c_size_t),
                    ("JobMemoryLimit", ctypes.c_size_t),
                    ("PeakProcessMemoryLimit", ctypes.c_size_t),
                    ("PeakJobMemoryLimit", ctypes.c_size_t),
                ]

            info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
            JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE = 0x2000
            info.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE

            JobObjectExtendedLimitInformation = 9
            ret = kernel32.SetInformationJobObject(
                job,
                JobObjectExtendedLimitInformation,
                ctypes.byref(info),
                ctypes.sizeof(info)
            )
            if ret:
                cls._job_handle = job
                return job
            else:
                kernel32.CloseHandle(job)
                return None
        except Exception:
            return None

    @classmethod
    def assign_process(cls, pid: int) -> bool:
        if os.name != "nt" or not pid or pid <= 0:
            return False
        job = cls.get_or_create_job()
        if not job:
            return False
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            PROCESS_SET_QUOTA = 0x0100
            PROCESS_TERMINATE = 0x0001
            h_proc = kernel32.OpenProcess(PROCESS_SET_QUOTA | PROCESS_TERMINATE, False, pid)
            if not h_proc:
                return False
            success = kernel32.AssignProcessToJobObject(job, h_proc)
            kernel32.CloseHandle(h_proc)
            return bool(success)
        except Exception:
            return False

class DefensiveCircuitBreaker:
    """Circuit breakers for Windows NTFS and concurrency-failure mitigation."""
    @staticmethod
    def kill_process_tree(pid: int, timeout_sec: float = 2.0) -> bool:
        if not pid or pid <= 0:
            return False
        try:
            if os.name == "nt":
                cmd = ["taskkill", "/F", "/T", "/PID", str(pid)]
                res = subprocess.run(
                    cmd, 
                    stdout=subprocess.DEVNULL, 
                    stderr=subprocess.DEVNULL, 
                    check=False,
                    timeout=timeout_sec
                )
                return res.returncode == 0
            else:
                import signal
                pgid = os.getpgid(pid)
                os.killpg(pgid, signal.SIGKILL)
                return True
        except subprocess.TimeoutExpired:
            return False
        except Exception:
            return False

    @staticmethod
    def force_remove_readonly(func, path, exc_info):
        try:
            os.chmod(path, stat.S_IWRITE)
            func(path)
        except Exception:
            pass

    @classmethod
    def safe_worktree_cleanup(cls, pid: Optional[int], worktree_path: str, max_retries: int = 4, base_delay: float = 0.25) -> bool:
        if pid:
            cls.kill_process_tree(pid)

        current_cwd = os.getcwd()
        if os.path.abspath(worktree_path) in os.path.abspath(current_cwd):
            os.chdir(os.path.dirname(worktree_path))

        subprocess.run(["git", "worktree", "unlock", worktree_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)

        for attempt in range(max_retries):
            res = subprocess.run(["git", "worktree", "remove", "--force", worktree_path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            if res.returncode == 0 and not os.path.exists(worktree_path):
                break
            
            if os.path.exists(worktree_path):
                shutil.rmtree(worktree_path, onerror=cls.force_remove_readonly)
                if not os.path.exists(worktree_path):
                    break
            
            jitter = random.uniform(0.05, 0.15)
            delay = (base_delay * (2 ** attempt)) + jitter
            time.sleep(delay)

        cls.sanitize_git_locks()
        subprocess.run(["git", "worktree", "prune"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        return not os.path.exists(worktree_path)

    @staticmethod
    def spawn_supervised_process(cmd: List[str], **kwargs) -> subprocess.Popen:
        """Spawn a subprocess, atomically assigning it to WindowsJobObjectGuard."""
        proc = subprocess.Popen(cmd, **kwargs)
        if proc.pid and os.name == "nt":
            WindowsJobObjectGuard.assign_process(proc.pid)
        return proc

    @staticmethod
    def sanitize_git_locks(lock_timeout_seconds: float = 5.0, target_path: Optional[str] = None):
        """Clear index.lock in the root repository and in ephemeral git worktrees."""
        base = target_path or os.getcwd()
        git_target = os.path.join(base, ".git")
        git_dir = None

        if os.path.isdir(git_target):
            git_dir = git_target
        elif os.path.isfile(git_target):
            # In a git worktree, .git is a file containing: gitdir: <path>
            try:
                with open(git_target, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                if content.startswith("gitdir:"):
                    raw_dir = content[len("gitdir:"):].strip()
                    git_dir = raw_dir if os.path.isabs(raw_dir) else os.path.abspath(os.path.join(base, raw_dir))
            except Exception:
                pass

        if not git_dir or not os.path.exists(git_dir):
            return

        lock_file = os.path.join(git_dir, "index.lock")
        if os.path.exists(lock_file):
            try:
                age = time.time() - os.path.getmtime(lock_file)
                if age > lock_timeout_seconds:
                    if os.name == "nt":
                        out = subprocess.check_output(["tasklist", "/FI", "IMAGENAME eq git.exe"], text=True)
                        has_git = "git.exe" in out
                    else:
                        out = subprocess.check_output(["pgrep", "-x", "git"], text=True)
                        has_git = bool(out.strip())
                    
                    if not has_git:
                        os.chmod(lock_file, stat.S_IWRITE)
                        os.remove(lock_file)
            except Exception:
                pass

# ---------------------------------------------------------------------------
# HARNESS X ABSTRACTION CONTRACT AND CONCRETE ADAPTERS
# ---------------------------------------------------------------------------
class BaseHarnessAdapter:
    """
    Abstraction contract for any executing Harness X.
    Defines the pure, invariant primitives the deterministic control plane requires
    of an agent execution environment (CLI, desktop GUI, IDE or cloud API).
    """
    def compile_dispatch(self, frontier: List[Dict[str, Any]], **kwargs) -> Any:
        """Compile the atomic dispatch order for the topological frontier."""
        raise NotImplementedError("Harness X must implement compile_dispatch")

    def compile_remediation(self, task_id: str, defect_report: Dict[str, Any], **kwargs) -> Any:
        """Compile the targeted remediation directive for audited defects."""
        raise NotImplementedError("Harness X must implement compile_remediation")


class AntigravityHarnessAdapter(BaseHarnessAdapter):
    """Concrete Harness X instantiation for Google Antigravity (lane B)."""
    @staticmethod
    def to_antigravity(frontier: List[Dict[str, Any]], parent_conv_id: str = "parent_orchestrator") -> Dict[str, Any]:
        assert_no_gates(frontier)  # C2: a gate must never reach a harness
        invocations = []
        for step in frontier:
            sid = step["id"]
            agent_role = step.get("agent", "cs-agent-designer")
            is_writer = step.get("type", "action") == "action"
            workspace_mode = "branch" if is_writer else "inherit"

            task_prompt = (
                f"DETERMINISTIC TASK: [{sid}]\n"
                f"Description: {step.get('description', '')}\n"
                f"Input contracts: {json.dumps(step.get('inputs', []))}\n"
                f"Required output contracts: {json.dumps(step.get('outputs', []))}\n\n"
                f"--- RETURN AND CRYPTOGRAPHIC SAFETY MANDATE ---\n"
                f"1. Deliver your artifacts by calling 'send_message'.\n"
                f"   - Recipient: '{parent_conv_id}'\n"
                f"   - Message: your contract wrapped in the Canonical Contract Envelope JSON.\n"
                f"2. Never expose or alter internal signatures such as 'thought_signature'.\n"
                f"3. Assigned isolation: '{workspace_mode}'."
            )

            invocations.append({
                "TypeName": agent_role,
                "Role": f"Specialist for {sid}",
                "Workspace": workspace_mode,
                "Prompt": task_prompt
            })

        return {
            "tool": "invoke_subagent",
            "arguments": {"Subagents": invocations}
        }

    def compile_dispatch(self, frontier: List[Dict[str, Any]], **kwargs) -> Any:
        parent_conv = kwargs.get("parent_conv_id", "parent_orchestrator")
        return self.to_antigravity(frontier, parent_conv)

    def compile_remediation(self, task_id: str, defect_report: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        parent_conv_id = kwargs.get("parent_conv_id", "parent_orchestrator")
        defects = defect_report.get("defects", [])
        remediation_prompt = (
            f"TARGETED REMEDIATION REQUIRED: [{task_id}]\n"
            f"Audit verdict: FAIL (score: {defect_report.get('score', 0)}/100)\n"
            f"Audited defects: {json.dumps(defects, indent=2)}\n\n"
            f"--- REMEDIATION MANDATE ---\n"
            f"1. Fix only the defects listed above; change nothing else.\n"
            f"2. Return the corrected contract via 'send_message' to '{parent_conv_id}'.\n"
            f"3. Preserve all 6 canonical exit conditions."
        )
        return {
            "tool": "invoke_subagent",
            "arguments": {
                "Subagents": [{
                    "TypeName": kwargs.get("agent_role", "cs-agent-designer"),
                    "Role": f"Remediation Specialist for {task_id}",
                    "Workspace": "branch",
                    "Prompt": remediation_prompt
                }]
            }
        }


class ClaudeCodeHarnessAdapter(BaseHarnessAdapter):
    """Concrete Harness X instantiation for the Anthropic Claude Code CLI (lane A)."""
    @staticmethod
    def to_claude_code(frontier: List[Dict[str, Any]], worktrees_base: str = ".claude/worktrees") -> List[str]:
        assert_no_gates(frontier)  # C2: a gate must never reach a harness
        cmds = [
            "#!/usr/bin/env bash",
            "# Unattended concurrent Claude Code invocation with robust isolation",
            "set -euo pipefail",
            f"mkdir -p {worktrees_base}"
        ]
        pids = []
        for step in frontier:
            sid = step["id"]
            agent_name = step.get("agent", "cs-agent-designer")
            wt = f"{worktrees_base}/{sid}"
            pid_var = f"PID_{sid.replace('-', '_')}"

            cmds.extend([
                f"echo '[DISPATCH] Inicializando worktree aislado para {sid}...'",
                f"git worktree add -B worktree-{sid} {wt} HEAD || true",
                f"mkdir -p {wt}/.claude",
                f"cp -r .claude/agents {wt}/.claude/ || cp -r agents {wt}/.claude/ || true",
                f"cp -r .claude/skills {wt}/.claude/ 2>/dev/null || true"
            ])

            dual_prompt = (
                f"<system_policy>\n"
                f"  <tool_calling_mandate>\n"
                f"    1. Prefer the typed JSON contract over narration. A brief\n"
                f"       sentence before it is allowed; long preambles are not.\n"
                f"    2. Do not include internal or system XML tags in your response.\n"
                f"    3. HUMAN GATE EXCEPTION: at a step with requires_approval true,\n"
                f"       prose directed at the human reviewer is REQUIRED. Present the\n"
                f"       manifest and wait for a recorded decision before doing the work.\n"
                f"  </tool_calling_mandate>\n"
                f"</system_policy>\n\n"
                f"<task_execution>\n"
                f"  Step: {sid}\n"
                f"  Description: {step.get('description', '')}\n"
                f"  Required outputs: {json.dumps(step.get('outputs', []))}\n"
                f"</task_execution>\n\n"
                f"<pre_flight_checklist>\n"
                f"  [ ] Is the artifact wrapped in the Canonical Contract Envelope?\n"
                f"  [ ] If it produces H2: are the 6 canonical exit conditions present?\n"
                f"  [ ] If it produces H3: are baseline scores >= 0.85?\n"
                f"</pre_flight_checklist>"
            )
            escaped_prompt = dual_prompt.replace('"', '\\"')

            cmds.extend([
                f"claude --agent {agent_name} \\\n"
                f"  -p \"{escaped_prompt}\" \\\n"
                f"  --allowedTools \"Read,Edit,Write,Bash\" \\\n"
                f"  --output-format json > {wt}/result.json 2> {wt}/error.log &\n",
                f"{pid_var}=$!",
                f"echo '[DISPATCH] Tarea {sid} ejecutandose con PID ${pid_var}'"
            ])
            pids.append(f"${pid_var}")

        cmds.append("echo '[BARRIER] Waiting for all subagents to finish...'")
        cmds.append(f"wait {' '.join(pids)}")
        cmds.append("echo '[BARRIER] Superstep completed successfully in Claude Code.'")
        return cmds

    def compile_dispatch(self, frontier: List[Dict[str, Any]], **kwargs) -> Any:
        wt_base = kwargs.get("worktrees_base", ".claude/worktrees")
        return self.to_claude_code(frontier, wt_base)

    def compile_remediation(self, task_id: str, defect_report: Dict[str, Any], **kwargs) -> List[str]:
        worktrees_base = kwargs.get("worktrees_base", ".claude/worktrees")
        agent_name = kwargs.get("agent_name", "cs-agent-designer")
        wt = f"{worktrees_base}/{task_id}"
        defects_json = json.dumps(defect_report.get("defects", []))
        remediation_prompt = (
            f"<remediation_mandate>\n"
            f"  Task: {task_id}\n"
            f"  Verdict: FAIL (score: {defect_report.get('score', 0)}/100)\n"
            f"  Defects raised by the H4 auditor: {defects_json}\n"
            f"  Patch only the defects listed above; change nothing else.\n"
            f"  Return only the corrected contract, wrapped in the Canonical Contract Envelope.\n"
            f"</remediation_mandate>"
        )
        escaped_prompt = remediation_prompt.replace('"', '\\"')
        return [
            "#!/usr/bin/env bash",
            f"# Unattended surgical remediation invocation for {task_id}",
            "set -euo pipefail",
            f"cd {wt} || exit 1",
            f"claude --agent {agent_name} \\\n  -p \"{escaped_prompt}\" \\\n  --allowedTools \"Read,Edit,Write,Bash\" \\\n  --output-format json > result.json 2> remediation_error.log",
            f"echo '[REMEDIATION] Surgical patch completed for {task_id}.'"
        ]


class HarnessAdapter:
    """Unified, backward-compatible facade over the harness adapters."""
    to_antigravity = staticmethod(AntigravityHarnessAdapter.to_antigravity)
    to_claude_code = staticmethod(ClaudeCodeHarnessAdapter.to_claude_code)


# ---------------------------------------------------------------------------
# STREAMING IPC BIDIRECCIONAL NDJSON (DESKTOP GUI / ELECTRON / IDE HARNESS)
# ---------------------------------------------------------------------------
def run_ipc_ndjson(workflow_file: str, db_path: str):
    """
    Bidirectional NDJSON IPC streaming protocol for desktop front-ends.
    Keeps an Electron event loop responsive by streaming continuously to stdout
    with an immediate sys.stdout.flush() after each message.
    """
    persistence = StatePersistenceEngine(db_path)
    feedback_ctrl = AuditFeedbackController(persistence)

    with open(workflow_file, "r", encoding="utf-8") as f:
        dag = WorkflowDAG(f.read())

    def emit_event(event_type: str, data: Any):
        out = {"event": event_type, "timestamp": time.time(), "payload": data}
        sys.stdout.write(json.dumps(out) + "\n")
        sys.stdout.flush()

    emit_event("EVT_READY", {
        "workflow": dag.name,
        "data_version": persistence.get_data_version(),
        "pid": os.getpid()
    })

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception as e:
            emit_event("EVT_ERROR", {"error": f"Invalid JSON command: {str(e)}"})
            continue

        cmd = req.get("cmd") or req.get("command")
        if not cmd:
            emit_event("EVT_ERROR", {"error": "Missing 'cmd' in request"})
            continue

        try:
            if cmd == "GET_FRONTIER":
                completed = set(req.get("completed", []))
                approved = approved_task_ids(dag, db_path, persistence)
                frontier, awaiting = dag.get_frontier(completed, approved)
                emit_event("EVT_FRONTIER", {
                    "frontier": frontier,
                    "count": len(frontier),
                    "awaiting_approval": [s["id"] for s in awaiting]
                })
                if awaiting:
                    # The same description --list-gates prints, so a front-end
                    # shows the reviewed contracts and the risk ids to accept.
                    emit_event("EVT_AWAITING_APPROVAL", {
                        "gates": [describe_gate(s, persistence) for s in awaiting]
                    })

            elif cmd == "GET_DATA_VERSION":
                emit_event("EVT_DATA_VERSION", {
                    "data_version": persistence.get_data_version()
                })

            elif cmd == "STAGE_ARTIFACT":
                task_id = req["task_id"]
                superstep = req["superstep"]
                contract_type = req["contract_type"]
                payload = req["payload"]
                is_valid, errors = persistence.stage_artifact(task_id, superstep, contract_type, payload)
                emit_event("EVT_STAGED", {
                    "task_id": task_id,
                    "is_valid": is_valid,
                    "errors": errors,
                    "data_version": persistence.get_data_version()
                })

            elif cmd == "PROCESS_AUDIT_FEEDBACK":
                task_id = req["task_id"]
                verdict = req["verdict"]
                payload = req["payload"]
                result = feedback_ctrl.process_verdict(task_id, verdict, payload)
                emit_event("EVT_AUDIT_FEEDBACK", {
                    "task_id": task_id,
                    "result": result,
                    "data_version": persistence.get_data_version()
                })

            elif cmd == "COMMIT_SUPERSTEP":
                superstep = req["superstep"]
                task_ids = req["task_ids"]
                success = persistence.commit_superstep(superstep, task_ids)
                emit_event("EVT_COMMITTED", {
                    "superstep": superstep,
                    "success": success,
                    "data_version": persistence.get_data_version()
                })

            elif cmd == "RESUME_WORKFLOW":
                persisted_completed = persistence.get_completed_tasks(dag.name)
                approved = approved_task_ids(dag, db_path, persistence)
                frontier, awaiting = dag.get_frontier(persisted_completed, approved)
                emit_event("EVT_RESUMED", {
                    "workflow": dag.name,
                    "completed_steps": sorted(persisted_completed),
                    "frontier": frontier,
                    "awaiting_approval": [s["id"] for s in awaiting],
                    "is_completed": len(persisted_completed) == len(dag.steps)
                })

            elif cmd in ("APPROVE_GATE", "REJECT_GATE"):
                # The same path as the CLI. A front-end that recorded decisions
                # through its own call would bind a different material, or none.
                try:
                    result = decide_gate(
                        dag, req["task_id"],
                        "APPROVED" if cmd == "APPROVE_GATE" else "REJECTED",
                        req.get("approver", ""),
                        rationale=req.get("rationale"),
                        accepted_risks=req.get("accepted_risks"),
                        db_path=db_path, persistence=persistence)
                    emit_event("EVT_APPROVAL_RECORDED", result)
                except ApprovalError as exc:
                    emit_event("EVT_ERROR", {"error": str(exc)})

            elif cmd == "KILL_PROCESS_TREE":
                target_pid = req["pid"]
                killed = DefensiveCircuitBreaker.kill_process_tree(target_pid)
                emit_event("EVT_PROCESS_KILLED", {"pid": target_pid, "success": killed})

            elif cmd in ("QUIT", "EXIT"):
                emit_event("EVT_EXITING", {"message": "Shutting down IPC runner gracefully"})
                break

            else:
                emit_event("EVT_ERROR", {"error": f"Unknown command: {cmd}"})

        except Exception as err:
            emit_event("EVT_ERROR", {"cmd": cmd, "error": str(err)})

# ---------------------------------------------------------------------------
# CLI PRINCIPAL
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Deterministic Workflow Dispatcher (stdlib-only)")
    parser.add_argument("--workflow", required=True, help="Path to the workflow .md file")
    parser.add_argument("--completed", default="", help="Comma-separated ids of completed steps")
    parser.add_argument("--resume", action="store_true", help="Resume the workflow from completed-step state recorded in the SQLite WAL store")
    parser.add_argument("--harness", choices=["antigravity", "claude-code", "json"], default="antigravity")
    parser.add_argument("--execute", action="store_true",
                        help="Run the closed BSP superstep loop instead of printing "
                             "a single dispatch plan. Drives the graph to completion "
                             "through the Harness X contract, halting at gates.")
    parser.add_argument("--adapter", choices=["simulated", "claude-code"],
                        default="simulated",
                        help="Harness adapter used by --execute. 'simulated' closes "
                             "the cycle deterministically without spawning agents; "
                             "'claude-code' spawns real agents and costs real tokens.")
    parser.add_argument("--max-supersteps", type=int, default=20,
                        help="Exit condition max_iterations: hard cap on supersteps.")
    parser.add_argument("--max-dispatches", type=int, default=200,
                        help="Exit condition budget: hard cap on dispatched tasks.")
    parser.add_argument("--max-attempts", type=int,
                        default=DEFAULT_MAX_ATTEMPTS,
                        help="Audit cycles a contract may consume before the "
                             "loop escalates to a human. 1 disables remediation: "
                             "the first rejection escalates immediately.")
    parser.add_argument("--agent-budget-usd", type=float, default=1.0,
                        help="Per-agent spend ceiling passed to the harness. Measured "
                             "in dollars even on a subscription, where it caps quota "
                             "consumption rather than billing.")
    parser.add_argument("--db", default=".workflow_state.db", help="Path to the SQLite WAL database")
    parser.add_argument("--ipc-ndjson", action="store_true", help="Enable the bidirectional NDJSON IPC streaming protocol for desktop front-ends")
    parser.add_argument("--json", action="store_true",
                        help="Emit the result as machine-readable JSON instead of text.")
    parser.add_argument("--list-gates", action="store_true",
                        help="Show the gates currently awaiting human approval.")
    # Repeatable. Without `action="append"` argparse keeps only the last value, so
    # `--approve a --approve b` silently recorded one decision and discarded the
    # other - on a gate system, where the operator's belief that they approved two
    # gates is exactly the thing that must not diverge from the ledger.
    parser.add_argument("--approve", metavar="TASK_ID", action="append",
                        help="Record approval for a gated step (needs --approver). "
                             "Repeatable.")
    parser.add_argument("--reject", metavar="TASK_ID", action="append",
                        help="Record rejection for a gated step (needs --approver "
                             "and --rationale). Repeatable.")
    parser.add_argument("--approver", default="",
                        help="Name of the human recording the decision. Mandatory "
                             "for --approve and --reject; anonymous is refused.")
    parser.add_argument("--rationale", default=None,
                        help="Reason for the decision. Mandatory for --reject.")
    parser.add_argument("--accept-risk", metavar="RISK_ID", action="append",
                        help="With --approve: accept one outstanding audit risk, "
                             "by the id --list-gates reports. Repeatable. Approving "
                             "a gate that reviews an audit verdict requires every "
                             "risk it carries to be accepted by id.")
    args = parser.parse_args()

    if args.ipc_ndjson:
        run_ipc_ndjson(args.workflow, args.db)
        return EXIT_OK

    with open(args.workflow, "r", encoding="utf-8") as f:
        dag = WorkflowDAG(f.read())

    # --- human decisions ---------------------------------------------------
    if args.approve or args.reject:
        # Order matters only for reporting; dict.fromkeys drops an id repeated on
        # the same command line without dropping a second, different decision.
        approvals = list(dict.fromkeys(args.approve or ()))
        rejections = list(dict.fromkeys(args.reject or ()))

        both = sorted(set(approvals) & set(rejections))
        if both:
            # Previously `args.approve or args.reject` resolved this by taking the
            # approval and discarding the rejection without a word. A contradiction
            # is not something to resolve by precedence.
            sys.stderr.write(
                "[GATE] refused: %s given as both --approve and --reject. State "
                "the intended decision once.\n" % ", ".join(both))
            return EXIT_ERROR

        decisions = ([(t, "APPROVED") for t in approvals] +
                     [(t, "REJECTED") for t in rejections])
        tokens = [t.strip() for t in (args.accept_risk or []) if t.strip()]
        if tokens and not approvals:
            sys.stderr.write("[GATE] refused: --accept-risk applies to --approve; "
                             "nothing was recorded\n")
            return EXIT_ERROR

        # Validate every decision before writing any. A batch that records half
        # the approvals and then stops on a typo leaves the operator believing they
        # granted what they granted, which is the failure this whole block guards.
        # Validation covers what each decision binds: the contracts its gate
        # reviews must exist, and every risk among them must be accepted by id.
        persistence = (StatePersistenceEngine(db_path=args.db)
                       if os.path.exists(args.db) else None)
        prepared = []
        try:
            for task_id, decision in decisions:
                try:
                    prepared.append(prepare_gate_decision(
                        dag, task_id, decision, args.approver, args.rationale,
                        accepted_risks=tokens if decision == "APPROVED" else None,
                        persistence=persistence, strict_tokens=False))
                except ApprovalError as exc:
                    sys.stderr.write("[GATE] refused on '%s': %s Nothing was "
                                     "recorded.\n" % (task_id, console_safe(exc)))
                    return EXIT_ERROR
        finally:
            if persistence is not None:
                persistence.close()

        # A risk id that names nothing in any approved gate is a typo or a stale
        # id. Recording it would log consent to nothing, next to a gate whose real
        # risk may have gone unaccepted.
        approved_batch = [p for p in prepared if p["decision"] == "APPROVED"]
        unknown = [t for t in tokens
                   if all(t in p["unmatched_tokens"] for p in approved_batch)]
        if unknown:
            sys.stderr.write("[GATE] refused: unknown risk id(s) %s; --list-gates "
                             "shows the ids each gate carries. Nothing was "
                             "recorded.\n" % console_safe(", ".join(unknown)))
            return EXIT_ERROR

        results = []
        for item in prepared:
            try:
                results.append(record_prepared_decision(item, db_path=args.db))
            except ApprovalError as exc:
                # Say what did land. Silence here would leave the ledger and the
                # operator's belief out of step, which is the defect being fixed.
                sys.stderr.write("[GATE] refused on '%s': %s\n"
                                 % (item["task_id"], console_safe(exc)))
                if results:
                    sys.stderr.write(
                        "[GATE] already recorded before the refusal: %s\n"
                        % ", ".join(r["task_id"] for r in results))
                return EXIT_ERROR

        if args.json:
            print(json.dumps(results, indent=2))
        else:
            for result in results:
                line = ("[GATE] %s recorded for '%s' by %s"
                        % (result["decision"], result["task_id"], result["approver"]))
                if result.get("accepted_risks"):
                    line += "; accepted risks: %s" % ", ".join(result["accepted_risks"])
                print(console_safe(line))
        return EXIT_OK

    if args.list_gates:
        completed = StatePersistenceEngine.load_completed_steps(args.db, dag.name)
        persistence = (StatePersistenceEngine(db_path=args.db)
                       if os.path.exists(args.db) else None)
        try:
            approved = approved_task_ids(dag, args.db, persistence)
            _, awaiting = dag.get_frontier(completed, approved)
            payload = [describe_gate(s, persistence) for s in awaiting]
        finally:
            if persistence is not None:
                persistence.close()
        if args.json:
            print(json.dumps({"workflow": dag.name, "awaiting_approval": payload},
                             indent=2))
        else:
            if not payload:
                print("[GATE] no gates awaiting approval in '%s'." % dag.name)
            for g in payload:
                print("[GATE] %s (type=%s, irreversible=%s)"
                      % (g["id"], g["type"], g["irreversible"]))
                print("       %s" % console_safe(g["description"][:140]))
                for c in g["reviewed_contracts"]:
                    print("       reviews %s  sha256 %s"
                          % (console_safe(c["contract_id"]), c["sha256"][:12]))
                for missing in g["missing"]:
                    print("       reviews %s, not committed yet: nothing can be "
                          "decided until it is" % missing)
                for r in g["risks"]:
                    print("       risk %s  %s  %s: %s"
                          % (console_safe(r["label"]), r["severity"],
                             console_safe(r["component"] or "unspecified"),
                             console_safe(r["finding"][:100])))
                hint = "".join(" --accept-risk %s" % console_safe(r["label"])
                               for r in g["risks"])
                print("       approve with: --approve %s --approver <name>%s"
                      % (g["id"], hint))
        return EXIT_OK

    completed = set(x.strip() for x in args.completed.split(",") if x.strip())

    if args.resume:
        persisted_completed = StatePersistenceEngine.load_completed_steps(args.db, dag.name)
        if persisted_completed:
            sys.stderr.write(f"[RESUME] Detected {len(persisted_completed)} completed steps on disk for '{dag.name}': {sorted(persisted_completed)}\n")
            sys.stderr.flush()
            completed.update(persisted_completed)
        else:
            sys.stderr.write(f"[RESUME] No previously completed steps found for '{dag.name}'. Starting from the beginning.\n")
            sys.stderr.flush()

    # --- EXECUTE: the closed BSP loop --------------------------------------
    # Without --execute this tool computes one frontier and prints a dispatch
    # plan; something else was expected to run it, collect results and call back,
    # and nothing ever did. --execute drives the graph to completion through the
    # Harness X contract instead.
    if args.execute:
        import bsp_engine
        import harness_contract
        if args.adapter == "claude-code":
            import claude_code_adapter
            # Spawns real agents. Left explicit rather than defaulted: an
            # orchestration that starts spending tokens because a flag defaulted
            # that way is a bad default, not a convenience.
            adapter = claude_code_adapter.ClaudeCodeHarnessAdapter(
                repo_root=".", max_budget_usd=args.agent_budget_usd)
            sys.stderr.write("[BSP] adapter=claude-code: this run spawns real "
                             "agents and consumes tokens.\n")
            sys.stderr.flush()
        else:
            adapter = harness_contract.SimulatedHarnessAdapter()
        # A recorded rejection is as much a fact as a recorded approval, and it
        # used to reach the engine as neither: `--reject` wrote a row nothing
        # read, so the reason a human gave for refusing a gate returned no work
        # to anyone and the run simply halted on that gate forever.
        rejections = {}
        for step_id, step in dag.steps.items():
            if not step_requires_approval(step):
                continue
            record = latest_approval(step_id, args.db)
            if record and record.get("decision") == "REJECTED":
                rejections[step_id] = record

        persistence = StatePersistenceEngine(db_path=args.db)
        engine = bsp_engine.BSPOrchestrator(
            dag, adapter,
            persistence=persistence,
            # Read at every superstep rather than once here. An audit that
            # reopens producers during this run commits new contracts, and an
            # approval given over the old ones must stop covering the new.
            approval_source=ApprovalSource(args.db, persistence),
            rejections=rejections,
            # --completed was only honoured by the plan-printing path, so there was
            # no way to start an execution part-way through a graph. Needed to
            # re-run one step in isolation without paying for its predecessors.
            seed_completed=completed,
            max_supersteps=args.max_supersteps,
            max_dispatches=args.max_dispatches,
            max_attempts=args.max_attempts)
        report = engine.run()
        if args.json:
            print(json.dumps(report.as_dict(), indent=2))
        else:
            print("[BSP] exit=%s after %d superstep(s): %s"
                  % (report.exit_condition, report.supersteps, report.reason))
            if getattr(report, "harness_error", ""):
                print("[BSP] HARNESS REFUSED: %s" % report.harness_error)
            for tid in sorted(report.completed):
                print("      completed %s" % tid)
            for tid in sorted(set(report.failed)):
                print("      FAILED    %s" % tid)
        if report.exit_condition == bsp_engine.EXIT_ESCALATION:
            # Exit 2 means "a gate is blocking, approve it". A harness that could
            # not run is an ordinary error: reporting it as 2 would tell an
            # operator to go approve something that does not exist.
            return EXIT_ERROR if report.harness_error else EXIT_AWAITING_APPROVAL
        return EXIT_OK if report.succeeded else EXIT_ERROR

    approved = approved_task_ids(dag, args.db)
    frontier, awaiting = dag.get_frontier(completed, approved)

    # --- THE GATE ----------------------------------------------------------
    # Nothing downstream of an unapproved gate may be dispatched. Halt cleanly
    # with a distinguishable exit code rather than blocking a headless process
    # forever. Governance spec section 7, conformance criterion C4.
    if awaiting:
        # Described without the ledger first, so the halt still names every gate
        # when persistence fails; the ledger then adds what each gate reviews.
        gates = [describe_gate(s) for s in awaiting]
        try:
            engine = StatePersistenceEngine(db_path=args.db)
            gates = [describe_gate(s, engine) for s in awaiting]
            engine.register_tasks(dag.name, 0, awaiting)
            cur = engine.conn.cursor()
            for g in gates:
                cur.execute("UPDATE execution_ledger SET state='AWAITING_APPROVAL', "
                            "updated_at=CURRENT_TIMESTAMP WHERE task_id=?;", (g["id"],))
            engine.conn.commit()
            engine.close()
        except Exception as exc:  # persistence is best-effort; the halt is not
            sys.stderr.write("[GATE] could not persist AWAITING_APPROVAL rows: %s\n"
                             % console_safe(exc))

        if args.json:
            print(json.dumps({
                "status": "AWAITING_APPROVAL",
                "workflow": dag.name,
                "awaiting_approval": gates,
                "dispatchable_blocked": [s["id"] for s in frontier],
            }, indent=2))
        else:
            sys.stderr.write(
                "[GATE] HALTED: %d step(s) await human approval in '%s'.\n"
                % (len(gates), dag.name))
            for g in gates:
                sys.stderr.write("       - %s (type=%s, irreversible=%s)\n"
                                 % (g["id"], g["type"], g["irreversible"]))
            sys.stderr.write(
                "       Review with: python scripts/workflow_runner.py --workflow %s "
                "--list-gates\n"
                "       Approve with: python scripts/workflow_runner.py --workflow %s "
                "--approve <id> --approver <name> [--accept-risk <id> ...]\n"
                % (args.workflow, args.workflow))
            sys.stderr.flush()
        return EXIT_AWAITING_APPROVAL

    if not frontier:
        all_done = completed.issuperset(dag.steps.keys())
        status_msg = "COMPLETED" if all_done else "IDLE"
        desc = "Every workflow step is recorded complete on disk." if all_done else "No pending tasks on the topological frontier."
        print(json.dumps({
            "status": status_msg,
            "workflow": dag.name,
            "message": desc,
            "completed_steps": sorted(completed),
            "total_steps": len(dag.steps)
        }, indent=2))
        return

    # --json forces the structured frontier report regardless of the selected
    # harness, so CI and wrappers get a stable machine-readable shape.
    if args.json:
        print(json.dumps({
            "workflow": dag.name,
            "harness": args.harness,
            "resumed": args.resume,
            "completed_steps": sorted(completed),
            "frontier": frontier,
            "total_steps": len(dag.steps),
        }, indent=2))
    elif args.harness == "antigravity":
        print(json.dumps(HarnessAdapter.to_antigravity(frontier), indent=2))
    elif args.harness == "claude-code":
        print("\n".join(HarnessAdapter.to_claude_code(frontier)))
    else:
        print(json.dumps({
            "workflow": dag.name,
            "resumed": args.resume,
            "completed_steps": sorted(completed),
            "frontier": frontier
        }, indent=2))

    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
