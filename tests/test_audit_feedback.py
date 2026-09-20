#!/usr/bin/env python3
"""Tests for the evaluator-optimizer feedback controller.

The engine tests prove the loop is wired; these prove it decides correctly, and
in particular that each of the three escalation reasons can actually be reached.

That is not a formality. The checks were originally ordered cap-first, and with
the mandated cap of 3 audit cycles `no_progress` needs two prior attempts to see
- so it could never fire before the cap pre-empted it. The branch existed, was
covered by no test, and was dead. Every assertion below that names a specific
`exit_condition` is guarding that ordering.

Python 3.8+ standard library only.
"""

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import audit_feedback as af       # noqa: E402


def verdict(score, status="FAIL", defects=None):
    return {"verdict": status, "score": score, "defects": defects or []}


class TestPromotion(unittest.TestCase):

    def setUp(self):
        self.log = af.InMemoryFeedbackLog()
        self.controller = af.AuditFeedbackController(self.log)

    def test_passing_verdict_promotes(self):
        decision = self.controller.process_verdict(
            "t", verdict(95, "PASS"), {"a": 1})
        self.assertEqual(decision["action"], af.ACTION_PROMOTE)

    def test_pass_below_threshold_does_not_promote(self):
        """A PASS label is not the criterion; the score is.

        This is the exact shape of the defect that prompted the acceptance gate:
        an artifact was accepted on a producer's own say-so.
        """
        decision = self.controller.process_verdict(
            "t", verdict(80, "PASS"), {"a": 1})
        self.assertEqual(decision["action"], af.ACTION_REMEDIATE)

    def test_pass_with_a_critical_defect_does_not_promote(self):
        decision = self.controller.process_verdict(
            "t", verdict(95, "PASS", [{"severity": "CRITICAL"}]), {"a": 1})
        self.assertEqual(decision["action"], af.ACTION_REMEDIATE)


class TestEscalationReasons(unittest.TestCase):
    """Each of the three reasons must be reachable, and distinguishable."""

    def setUp(self):
        self.log = af.InMemoryFeedbackLog()
        self.controller = af.AuditFeedbackController(self.log)

    def _run(self, attempts):
        """Feed (score, payload) pairs; return the final decision."""
        decision = None
        for score, payload in attempts:
            decision = self.controller.process_verdict("t", verdict(score), payload)
        return decision

    def test_first_failure_remediates(self):
        decision = self._run([(10, {"v": 1})])
        self.assertEqual(decision["action"], af.ACTION_REMEDIATE)
        self.assertEqual(decision["attempt"], 1)

    def test_repeated_payload_escalates_as_oscillation(self):
        same = {"v": "identical"}
        decision = self._run([(10, same), (20, same), (30, same)])
        self.assertEqual(decision["action"], af.ACTION_ESCALATE)
        self.assertEqual(decision["exit_condition"], "oscillation")

    def test_stalled_scores_escalate_as_no_progress(self):
        """Distinct payloads, non-improving scores: the stagnation diagnosis.

        Reachable only because `no_progress` is tested before the attempt cap.
        """
        decision = self._run([(40, {"v": 1}), (40, {"v": 2}), (40, {"v": 3})])
        self.assertEqual(decision["action"], af.ACTION_ESCALATE)
        self.assertEqual(decision["exit_condition"], "no_progress")

    def test_improving_but_insufficient_escalates_at_the_cap(self):
        """Genuine progress that still runs out of cycles is max_iterations."""
        decision = self._run([(10, {"v": 1}), (40, {"v": 2}), (70, {"v": 3})])
        self.assertEqual(decision["action"], af.ACTION_ESCALATE)
        self.assertEqual(decision["exit_condition"], "max_iterations")
        self.assertEqual(decision["attempt"], 3)

    def test_improvement_that_clears_the_threshold_promotes(self):
        self._run([(10, {"v": 1}), (40, {"v": 2})])
        decision = self.controller.process_verdict(
            "t", verdict(95, "PASS"), {"v": 3})
        self.assertEqual(decision["action"], af.ACTION_PROMOTE)


class TestAttemptAccounting(unittest.TestCase):

    def test_every_attempt_is_numbered_and_logged(self):
        log = af.InMemoryFeedbackLog()
        controller = af.AuditFeedbackController(log)
        for i in range(3):
            controller.process_verdict("t", verdict(10 * (i + 1)), {"v": i})
        self.assertEqual([r["attempt"] for r in log.get_audit_history("t")],
                         [1, 2, 3])

    def test_max_attempts_of_one_disables_remediation(self):
        controller = af.AuditFeedbackController(
            af.InMemoryFeedbackLog(), max_attempts=1)
        decision = controller.process_verdict("t", verdict(10), {"v": 1})
        self.assertEqual(decision["action"], af.ACTION_ESCALATE)
        self.assertEqual(decision["exit_condition"], "max_iterations")

    def test_attempts_spent_before_an_escalation_are_not_charged_again(self):
        """The ledger outlives a run; the cap must not.

        Observed on a real run that reused a ledger: it reported "Audit cycle
        cap reached (3/2)" and escalated on its first verdict, having tried
        nothing. An escalation hands the decision to a human, so a later run
        over the same task is a human choosing to continue - a fresh cycle.
        """
        log = af.InMemoryFeedbackLog()
        controller = af.AuditFeedbackController(log, max_attempts=2)

        first = controller.process_verdict("t", verdict(10), {"v": 1})
        self.assertEqual(first["action"], af.ACTION_REMEDIATE)
        second = controller.process_verdict("t", verdict(20), {"v": 2})
        self.assertEqual(second["action"], af.ACTION_ESCALATE)

        # A new run over the same ledger.
        third = controller.process_verdict("t", verdict(30), {"v": 3})
        self.assertEqual(
            third["action"], af.ACTION_REMEDIATE,
            "a run after an escalation must get its own cycle, not inherit a "
            "cap already spent")
        self.assertEqual(third["attempt"], 1)

    def test_attempts_within_one_cycle_still_accumulate(self):
        """The fix must not hand out unlimited attempts inside a single run."""
        controller = af.AuditFeedbackController(
            af.InMemoryFeedbackLog(), max_attempts=3)
        actions = [controller.process_verdict("t", verdict(10 * i), {"v": i})
                   ["action"] for i in range(1, 4)]
        self.assertEqual(actions, [af.ACTION_REMEDIATE, af.ACTION_REMEDIATE,
                                   af.ACTION_ESCALATE])

    def test_tasks_are_counted_independently(self):
        log = af.InMemoryFeedbackLog()
        controller = af.AuditFeedbackController(log)
        controller.process_verdict("a", verdict(10), {"v": 1})
        decision = controller.process_verdict("b", verdict(10), {"v": 1})
        self.assertEqual(decision["attempt"], 1,
                         "one task's attempts must not consume another's budget")


class TestFingerprint(unittest.TestCase):

    def test_key_order_does_not_change_the_fingerprint(self):
        """Otherwise a re-serialised identical artifact escapes the guard."""
        self.assertEqual(af.payload_fingerprint({"a": 1, "b": 2}),
                         af.payload_fingerprint({"b": 2, "a": 1}))

    def test_different_content_changes_the_fingerprint(self):
        self.assertNotEqual(af.payload_fingerprint({"a": 1}),
                            af.payload_fingerprint({"a": 2}))


class TestDegradedPersistence(unittest.TestCase):
    """A ledger that fails must not turn a bounded loop into an unbounded one."""

    class BrokenLog(object):
        def get_audit_history(self, task_id):
            raise RuntimeError("ledger unavailable")

        def log_audit_feedback(self, *args, **kwargs):
            raise RuntimeError("ledger unavailable")

    def test_decisions_survive_a_failing_ledger(self):
        controller = af.AuditFeedbackController(self.BrokenLog())
        decision = controller.process_verdict("t", verdict(10), {"v": 1})
        self.assertEqual(decision["action"], af.ACTION_REMEDIATE,
                         "a logging failure must not swallow the verdict")


if __name__ == "__main__":
    unittest.main()
