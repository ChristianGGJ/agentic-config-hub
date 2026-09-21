#!/usr/bin/env python3
"""Evaluator-optimizer feedback control for the deterministic control plane.

This module owns the decision an orchestrator makes when an audit returns FAIL:
remediate, escalate, or promote. It implements the state machine specified in
documentation/delivery/fase-2-orquestacion-logica-central.md section 5, together
with the two cognitive-protection algorithms of section 5.2.

Why it is a module of its own. The controller was written inside
`workflow_runner.py`, a 74 KB script that also owns the DAG, SQLite persistence,
worktree cleanup and four harness adapters. `bsp_engine.py` - the component that
actually needs the decision - imports only small, focused modules, and importing
the runner to reach one class would have inverted that dependency. The controller
is the orchestration-independent half of the loop, so it lives where both callers
can reach it without dragging a runtime behind it.

The persistence argument is duck-typed on purpose: it needs exactly two methods,
`get_audit_history(task_id)` and `log_audit_feedback(...)`. Anything providing
them - the SQLite engine, or a fake in a test - satisfies this module.

Python 3.8+ standard library only. Deterministic. No network, no LLM calls.
"""

import hashlib
import json
from typing import Any, Dict, List, Optional


#: Decisions `AuditFeedbackController.process_verdict` can return. The caller
#: branches on exactly these three; anything else is a bug in this module.
ACTION_PROMOTE = "PROMOTE"
ACTION_REMEDIATE = "REMEDIATE"
ACTION_ESCALATE = "ESCALATE"

#: Audit cycles a single contract may consume before the human decides. Three is
#: the figure fixed by CLAUDE.md ("3 audit cycles per component, then
#: escalation_trigger") and by the `max_attempts` field of the canonical
#: H4_DEFECT_REPORT envelope in the central spec.
DEFAULT_MAX_ATTEMPTS = 3

#: Score at or above which a contract is accepted, matching the HARDENED gate.
DEFAULT_SCORE_THRESHOLD = 90


def payload_fingerprint(payload: Dict[str, Any]) -> str:
    """Canonical SHA-256 of a contract payload.

    Canonical means sorted keys and ASCII escaping, so two payloads that differ
    only in key order or unicode representation hash identically. Without that,
    an agent that re-emits the same work in a different key order would defeat
    the oscillation check it is meant to trip.
    """
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class InMemoryFeedbackLog(object):
    """A feedback log for runs with no SQLite ledger attached.

    The controller derives the attempt number from the history it is given, so a
    persistence layer that silently returns nothing makes every attempt look like
    the first - and an attempt cap that is never reached is an unbounded loop.
    This keeps the cap honest when the ledger is absent, at the cost of forgetting
    the history when the process exits, which is the correct trade for a run that
    already chose not to persist anything.
    """

    def __init__(self):
        self.rows = {}

    def get_audit_history(self, task_id: str) -> List[Dict[str, Any]]:
        return list(self.rows.get(task_id, ()))

    def log_audit_feedback(self, task_id: str, attempt: int, verdict: str,
                           score: int, defect_report: Dict[str, Any],
                           payload_hash: str, status: str = "PENDING") -> None:
        self.rows.setdefault(task_id, []).append({
            "attempt": attempt, "verdict": verdict, "score": score,
            "payload_hash": payload_hash, "status": status,
        })


class OscillationDetector(object):
    """Detect a loop that has returned to a state it already visited."""

    @staticmethod
    def is_oscillating(history_hashes: List[str]) -> bool:
        """True when the newest payload hash repeats an earlier one.

        Needs at least three observations: two identical payloads in a row are a
        stalled retry, which `no_progress` diagnoses more precisely. A repeat
        across a gap is the A -> B -> A signature the spec names.
        """
        if len(history_hashes) < 3:
            return False
        latest = history_hashes[-1]
        return latest in history_hashes[:-1]


class AuditFeedbackController(object):
    """Decide what happens to a contract after an audit verdict.

    The order of the checks is load-bearing. Oscillation is tested before
    stagnation, and stagnation before the attempt cap, because all three can be
    true on the same attempt and the operator reads the reason. Testing the cap
    first - as the original ordering did - made `no_progress` unreachable at the
    mandated cap of 3: the specific diagnosis was always masked by the generic
    one. An exit condition that cannot fire is not a control.
    """

    def __init__(self, persistence: Any,
                 max_attempts: int = DEFAULT_MAX_ATTEMPTS,
                 score_threshold: int = DEFAULT_SCORE_THRESHOLD):
        self.persistence = persistence
        self.max_attempts = max_attempts
        self.score_threshold = score_threshold

    def _log(self, task_id: str, attempt: int, verdict: str, score: int,
             report: Dict[str, Any], payload_hash: str, status: str) -> None:
        """Record the attempt. A failure to log must not swallow the decision.

        The ledger is evidence, not control flow: if the write fails the caller
        still needs the verdict, and losing the decision because the audit trail
        hiccuped would turn a recoverable logging error into a stalled run.
        """
        try:
            self.persistence.log_audit_feedback(
                task_id, attempt, verdict, score, report, payload_hash, status)
        except Exception:
            pass

    @staticmethod
    def cycle_history(history: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """The attempts belonging to the current audit cycle.

        The ledger outlives a run, and the attempt count is derived from it, so
        attempts spent yesterday were counted against today's cap. Observed: a
        run reusing a ledger reported "Audit cycle cap reached (3/2)" and
        escalated on its first verdict, having tried nothing at all.

        An escalation is the boundary. Once a task escalates, the decision
        passed to a human; if the engine is running again over that task, a
        human chose to run it, and that choice starts a fresh cycle. Attempts
        before the last escalation are history, not budget.

        Within one run nothing changes: attempts accumulate exactly as before,
        because none of them has escalated yet.
        """
        for index in range(len(history) - 1, -1, -1):
            if str(history[index].get("status", "")).upper() == "ESCALATED":
                return history[index + 1:]
        return history

    def record_resolution(self, task_id: str, payload: Dict[str, Any],
                          score: int = DEFAULT_SCORE_THRESHOLD,
                          measurements: Optional[Dict[str, Any]] = None) -> int:
        """Close the loop in the ledger when a remediated contract is accepted.

        Without this the trail stops at the rejection: a contract that failed
        once and then passed leaves a single PENDING row, so the ledger reports
        an open defect on work that actually converged. `process_verdict` cannot
        stand in for it - contract types with no numeric score would fall through
        its threshold test and be logged as a second failure.

        Returns the attempt number recorded.
        """
        try:
            attempt = len(self.persistence.get_audit_history(task_id)) + 1
        except Exception:
            attempt = 1
        report = {
            "contract_type": "H4_AUDIT_VERDICT",
            "metadata": {"target_task": task_id, "attempt_number": attempt},
            "evaluation": {"verdict": "PASS", "measurements": measurements or {}},
            "verdict": "PASS",
            "score": score,
            "defects": [],
        }
        self._log(task_id, attempt, "PASS", score, report,
                  payload_fingerprint(payload), "RESOLVED")
        return attempt

    def process_verdict(self, task_id: str, verdict_contract: Dict[str, Any],
                        payload: Dict[str, Any]) -> Dict[str, Any]:
        """Return the next action for `task_id` given an audit verdict.

        Returns a dict whose "action" is PROMOTE, REMEDIATE or ESCALATE. A
        REMEDIATE result carries the defect report the producer must act on; an
        ESCALATE result carries the reason the human needs.
        """
        payload_hash = payload_fingerprint(payload)

        verdict = verdict_contract.get("verdict", "FAIL")
        score = verdict_contract.get("score", 0)
        defects = verdict_contract.get("defects", [])
        criticals = [d for d in defects if d.get("severity") == "CRITICAL"]

        try:
            history = self.persistence.get_audit_history(task_id)
        except Exception:
            history = []
        history = self.cycle_history(history)
        hashes = [h["payload_hash"] for h in history] + [payload_hash]
        attempt = len(history) + 1

        if verdict == "PASS" and score >= self.score_threshold and not criticals:
            self._log(task_id, attempt, verdict, score, verdict_contract,
                      payload_hash, "RESOLVED")
            return {
                "action": ACTION_PROMOTE,
                "attempt": attempt,
                "message": "Audit passed (%s/100). Promoting contract." % score,
            }

        # -- oscillation: the most specific diagnosis available ---------------
        if OscillationDetector.is_oscillating(hashes):
            self._log(task_id, attempt, verdict, score, verdict_contract,
                      payload_hash, "ESCALATED")
            return {
                "action": ACTION_ESCALATE,
                "attempt": attempt,
                "exit_condition": "oscillation",
                "reason": ("Oscillation detected on attempt %d: this payload "
                           "repeats one already audited and rejected. The "
                           "producer is cycling, not converging." % attempt),
            }

        # -- no progress: two consecutive cycles without improvement ----------
        # Spec section 5.2: Score_k <= Score_{k-1} <= Score_{k-2}.
        if len(history) >= 2 and score <= history[-1]["score"] \
                and history[-1]["score"] <= history[-2]["score"]:
            self._log(task_id, attempt, verdict, score, verdict_contract,
                      payload_hash, "ESCALATED")
            return {
                "action": ACTION_ESCALATE,
                "attempt": attempt,
                "exit_condition": "no_progress",
                "reason": ("No progress across two consecutive remediation "
                           "cycles (scores %s -> %s -> %s). Further attempts "
                           "would spend budget without converging."
                           % (history[-2]["score"], history[-1]["score"], score)),
            }

        # -- attempt cap ------------------------------------------------------
        if attempt >= self.max_attempts:
            self._log(task_id, attempt, verdict, score, verdict_contract,
                      payload_hash, "ESCALATED")
            return {
                "action": ACTION_ESCALATE,
                "attempt": attempt,
                "exit_condition": "max_iterations",
                "reason": ("Audit cycle cap reached (%d/%d). The human decides "
                           "whether to continue." % (attempt, self.max_attempts)),
            }

        self._log(task_id, attempt, verdict, score, verdict_contract,
                  payload_hash, "PENDING")
        return {
            "action": ACTION_REMEDIATE,
            "attempt": attempt,
            "defect_report": verdict_contract,
            "instructions": ("Apply differential patches for the %d defect(s) "
                             "identified; change nothing else." % len(defects)),
        }


def build_defect_report(task_id: str, verdict: str, score: int,
                        findings: List[str],
                        measurements: Optional[Dict[str, Any]] = None,
                        auditor_role: str = "contract_verifier",
                        attempt: int = 1,
                        max_attempts: int = DEFAULT_MAX_ATTEMPTS
                        ) -> Dict[str, Any]:
    """Build the canonical H4_DEFECT_REPORT envelope for a rejected contract.

    Centralised because the report is both the ledger's evidence and the
    producer's instruction sheet: two call sites building it separately is how
    the two drift apart.
    """
    return {
        "$schema": "agentic-config-hub/contracts/v1",
        "contract_type": "H4_DEFECT_REPORT",
        "metadata": {
            "target_task": task_id,
            "auditor_role": auditor_role,
            "attempt_number": attempt,
            "max_attempts": max_attempts,
        },
        "evaluation": {
            "verdict": verdict,
            "score": score,
            "score_threshold": DEFAULT_SCORE_THRESHOLD,
            "measurements": measurements or {},
        },
        # Flattened alongside `evaluation` because `process_verdict` reads
        # `verdict`, `score` and `defects` from the top level of the contract.
        "verdict": verdict,
        "score": score,
        "defects": _defects_from(findings, measurements),
    }


def _defects_from(findings, measurements):
    """Build the defect list, keeping the severity the auditor assigned.

    Every entry used to be stamped MAJOR. An auditor reporting 2 CRITICAL, 2
    HIGH, 2 MEDIUM and 2 LOW therefore reached the producer as eight identical
    items, so nothing could be prioritised and the ledger recorded none of the
    gravity. Severity is the whole point of a finding: it is what tells a
    producer which one to fix first.
    """
    detailed = (measurements or {}).get("blocking_details") or []
    if detailed:
        defects = [
            {
                "defect_id": d.get("defect_id") or "ACC-%03d" % (i + 1),
                "severity": d.get("severity") or "MAJOR",
                "category": "SECURITY",
                "component": d.get("component", ""),
                "finding": d.get("finding", ""),
            }
            for i, d in enumerate(detailed)
        ]
        # `findings` carries a rendered sentence per blocking detail ("CRITICAL
        # finding on X: <description>"), so a plain set difference kept both and
        # handed the producer every defect twice - once graded, once as MAJOR.
        # Match on the description the two share.
        described = [str(d.get("finding", "")) for d in detailed if d.get("finding")]
        extra = [f for f in findings
                 if not any(desc[:60] and desc[:60] in f for desc in described)]
        defects.extend(
            {
                "defect_id": "ACC-%03d" % (len(defects) + i + 1),
                "severity": "MAJOR",
                "category": "ACCEPTANCE_CRITERIA",
                "finding": finding,
            }
            for i, finding in enumerate(extra))
        return defects
    return [
        {
            "defect_id": "ACC-%03d" % (i + 1),
            "severity": "MAJOR",
            "category": "ACCEPTANCE_CRITERIA",
            "finding": finding,
        }
        for i, finding in enumerate(findings)
    ]
