#!/usr/bin/env python3
"""Shared conformance suite for the Harness X contract.

Written against the contract, not against any one adapter. `HarnessConformance`
below is a mixin of tests that every adapter must pass; a concrete adapter earns
coverage by adding four lines:

    class TestMyAdapter(HarnessConformance, unittest.TestCase):
        def make_adapter(self, fail_tasks=None):
            return MyAdapter(...)

That is the difference between a contract and a description. The production
Claude Code adapter inherits these same tests, so "implements IHarnessAdapter"
means something checkable rather than something claimed in a docstring.

Python 3.8+ standard library only.
"""

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import harness_contract as hc  # noqa: E402


# A two-step frontier plus one gated step, mirroring the canonical workflow shape:
# parallel producers that fan in, and a gate that must never be dispatched.
FRONTIER = [
    {"id": "produce-spec-a", "type": "action", "agent": "cs-agent-designer",
     "outputs": ["H2_Agent_Spec_Package"], "depends_on": []},
    {"id": "produce-spec-b", "type": "action", "agent": "cs-prompt-engineer",
     "outputs": ["H3_Prompt_Package"], "depends_on": []},
]
GATED_STEP = {"id": "manifest-gate", "type": "gate", "agent": "human-reviewer",
              "requires_approval": True, "depends_on": []}


class HarnessConformance(object):
    """Tests every Harness X adapter must pass. Mix into a TestCase."""

    def make_adapter(self, fail_tasks=None):
        raise NotImplementedError("conformance subclass must build an adapter")

    # -- contract completeness ---------------------------------------------

    def test_implements_all_seven_primitives(self):
        adapter = self.make_adapter()
        missing = hc.missing_primitives(adapter)
        self.assertEqual(
            missing, [],
            "adapter does not implement the canonical primitives: %s. The contract "
            "is all seven or none; a partial adapter cannot be driven by the "
            "control plane." % ", ".join(missing))

    # -- primitive 3: dispatch ----------------------------------------------

    def test_dispatch_returns_one_entry_per_task(self):
        adapter = self.make_adapter()
        dispatched = adapter.dispatch_frontier(1, FRONTIER)
        self.assertEqual(len(list(dispatched)), len(FRONTIER))

    def test_dispatch_refuses_a_gated_step(self):
        """A gate that reaches a harness has already failed."""
        adapter = self.make_adapter()
        with self.assertRaises(Exception):
            adapter.dispatch_frontier(1, FRONTIER + [GATED_STEP])

    # -- primitive 4: barrier ------------------------------------------------

    def test_barrier_reports_every_dispatched_task(self):
        adapter = self.make_adapter()
        adapter.dispatch_frontier(1, FRONTIER)
        results = adapter.await_synchronization_barrier(
            1, [s["id"] for s in FRONTIER], timeout_seconds=30.0)
        for step in FRONTIER:
            self.assertIn(step["id"], results,
                          "the barrier must account for every dispatched task; "
                          "returning early with workers unaccounted for is how a "
                          "fan-in silently loses results")

    def test_barrier_rejects_a_task_never_dispatched(self):
        adapter = self.make_adapter()
        with self.assertRaises(Exception):
            adapter.await_synchronization_barrier(1, ["never-dispatched"], 5.0)

    # -- primitive 5: collect ------------------------------------------------

    def test_collect_returns_a_valid_envelope(self):
        adapter = self.make_adapter()
        adapter.dispatch_frontier(1, FRONTIER)
        adapter.await_synchronization_barrier(
            1, [s["id"] for s in FRONTIER], 30.0)
        for step in FRONTIER:
            envelope = adapter.collect_contract_envelope(step["id"])
            hc.validate_envelope(envelope)
            self.assertEqual(envelope["task_id"], step["id"])

    def test_collect_raises_for_a_failed_task(self):
        """A failed worker must not yield a usable envelope.

        Returning an empty or partial envelope here is how an unaudited artifact
        reaches the ledger.
        """
        adapter = self.make_adapter(fail_tasks=["produce-spec-a"])
        adapter.dispatch_frontier(1, FRONTIER)
        adapter.await_synchronization_barrier(
            1, [s["id"] for s in FRONTIER], 30.0)
        with self.assertRaises(Exception):
            adapter.collect_contract_envelope("produce-spec-a")

    # -- primitive 6: circuit breaker ---------------------------------------

    def test_circuit_breaker_reports_a_boolean(self):
        adapter = self.make_adapter()
        adapter.dispatch_frontier(1, FRONTIER)
        result = adapter.enforce_circuit_breaker("produce-spec-a", None, None)
        self.assertIsInstance(result, bool)

    # -- primitive 7: events -------------------------------------------------

    def test_dispatch_emits_an_event(self):
        adapter = self.make_adapter()
        before = len(getattr(adapter, "events", []))
        adapter.dispatch_frontier(1, FRONTIER)
        self.assertGreater(
            len(getattr(adapter, "events", [])), before,
            "dispatch must be observable; an orchestration that emits nothing "
            "cannot be monitored or debugged")

    # -- determinism ---------------------------------------------------------

    def test_envelopes_are_deterministic_across_runs(self):
        """Two runs over the same frontier must produce identical envelopes.

        Without this the conformance suite itself becomes flaky, and a non-
        deterministic harness makes every downstream checksum meaningless.
        """
        envelopes = []
        for _ in range(2):
            adapter = self.make_adapter()
            adapter.dispatch_frontier(1, FRONTIER)
            adapter.await_synchronization_barrier(
                1, [s["id"] for s in FRONTIER], 30.0)
            envelopes.append([adapter.collect_contract_envelope(s["id"])["payload_sha256"]
                              for s in FRONTIER])
        self.assertEqual(envelopes[0], envelopes[1])


class TestSimulatedAdapter(HarnessConformance, unittest.TestCase):
    """The simulated harness must satisfy the full contract, not a subset."""

    def make_adapter(self, fail_tasks=None):
        return hc.SimulatedHarnessAdapter(fail_tasks=fail_tasks)


class TestEnvelopeValidation(unittest.TestCase):
    """Boundary validation of the Canonical Contract Envelope."""

    def test_valid_envelope_round_trips(self):
        env = hc.build_envelope("t1", "H2", {"a": 1}, producer="agent")
        self.assertIs(hc.validate_envelope(env), env)

    def test_missing_field_is_rejected(self):
        env = hc.build_envelope("t1", "H2", {"a": 1})
        del env["contract_type"]
        with self.assertRaises(hc.ContractEnvelopeError):
            hc.validate_envelope(env)

    def test_tampered_payload_is_rejected(self):
        """The checksum binds the envelope to its payload."""
        env = hc.build_envelope("t1", "H2", {"a": 1})
        env["payload"] = {"a": 2}
        with self.assertRaises(hc.ContractEnvelopeError):
            hc.validate_envelope(env)

    def test_non_dict_envelope_is_rejected(self):
        with self.assertRaises(hc.ContractEnvelopeError):
            hc.validate_envelope("not an envelope")


class TestIncompleteAdapterIsDetected(unittest.TestCase):
    """The completeness check must actually catch a partial implementation.

    Guards the guard: if missing_primitives() returned [] unconditionally, every
    conformance run above would pass vacuously.
    """

    def test_partial_adapter_is_reported(self):
        class Partial(hc.IHarnessAdapter):
            def dispatch_frontier(self, superstep, frontier_tasks):
                return []

        missing = hc.missing_primitives(Partial())
        self.assertNotIn("dispatch_frontier", missing)
        self.assertEqual(len(missing), len(hc.CANONICAL_PRIMITIVES) - 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
