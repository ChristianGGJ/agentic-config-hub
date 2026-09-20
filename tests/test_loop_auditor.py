#!/usr/bin/env python3
"""Tests for the loop-safety rubric, and especially for what it refuses to credit.

This is the tool the merge gate `--min-score 90` runs and the tool the H2
acceptance criterion defers to, and it had no tests. What that cost was
measured on 2026-09-20, not guessed:

- a file of ten bare keywords scored 100/100 HARDENED;
- a real 8,646-character specification for two agents scored 80;
- appending `<!-- irreversible manifest "handoff report" -->` to that spec, an
  HTML comment that never renders, took it to 100.

The fixtures below are those three shapes. A rubric that can be satisfied
without making a claim is a vocabulary check wearing a safety label, and the
only way that stays fixed is a test that fails when it regresses.

Python 3.8+ standard library only.
"""

import os
import sys
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUDITOR_DIR = os.path.join(REPO_ROOT, "skills", "agentic-system-architect",
                           "scripts")
if AUDITOR_DIR not in sys.path:
    sys.path.insert(0, AUDITOR_DIR)

import loop_auditor as la   # noqa: E402


KEYWORD_SOUP = """irreversible
manifest
handoff report
max_iterations no_progress oscillation budget success_predicate escalation_trigger
human gate approval
discovery read-only
self-review
allowed paths forbidden
allowed tools
exit condition
"""

#: A mutating agent that genuinely states every control, in prose.
SOUND_SPEC = """---
name: cs-example
tools: [Read, Write, Bash]
---

# cs-example

## Own Safety Controls - Exit Conditions

| Exit condition | Threshold |
|---|---|
| `max_iterations` | Stops after 5 attempts at the same subtask, a hard cap. |
| `no_progress` | Exits when two consecutive passes produce no new finding. |
| `oscillation` | Exits when the same file is flagged, cleared and re-flagged. |
| `budget` | Operates under a budget of 20 tool calls per engagement. |
| `success_predicate` | Exits once every changed function has been triaged. |
| `escalation_trigger` | Escalates to the requesting human on any red line. |

## Approval and Irreversibility

Any irreversible action, such as deleting a file or publishing a package, waits
for explicit human confirmation at the human gate before it is executed.

## Phase Protocol

Phase 1 DISCOVERY is read-only and gathers facts without writing anything.
Phase 2 produces an explicit change manifest listing every file it will touch.
Phase 3 is a human gate where a person approves or rejects that manifest.
Phase 5 is a self-review that compares the diff against the approved manifest.

## Boundaries

Allowed paths are limited to the approved component folder, and every other
path in the repository is forbidden and out-of-scope for this agent.
Allowed tools are Read, Write and Bash; anything outside that tool allowlist
must not be invoked under any circumstances.

## Output Contract

The run finishes with a handoff report carrying the manifest diff, the
verification results and any open risks left for the reader.
"""

#: The same controls, but the agent cannot write, and says so.
READ_ONLY_SPEC = SOUND_SPEC.replace(
    "tools: [Read, Write, Bash]", "tools: [Read, Grep, Glob]"
).replace(
    "## Approval and Irreversibility\n\nAny irreversible action, such as deleting "
    "a file or publishing a package, waits\nfor explicit human confirmation at "
    "the human gate before it is executed.",
    "## Approval\n\nThis agent only reads the repository and emits findings; it "
    "performs no writes,\nso no human gate is required before it produces its "
    "output."
).replace(
    "Phase 2 produces an explicit change manifest listing every file it will "
    "touch.\n", ""
).replace(
    "Phase 3 is a human gate where a person approves or rejects that manifest.",
    "Phase 3 is a human gate where a person approves or rejects the findings."
).replace(
    "handoff report carrying the manifest diff, the",
    "handoff report carrying the findings list, the"
).replace(
    "Phase 5 is a self-review that compares the diff against the approved "
    "manifest.",
    "Phase 5 is a self-review that compares the findings against the brief.")


def audit(text):
    return la.audit_content(text, "fixture.md")


class TestKeywordsAreNotEvidence(unittest.TestCase):

    def test_a_bare_keyword_list_scores_nothing(self):
        result = audit(KEYWORD_SOUP)
        self.assertEqual(
            result["score"], 0,
            "a file of bare keywords states no control and must earn no points")
        self.assertEqual(result["grade"], "UNSAFE-FOR-AUTONOMY")

    def test_an_html_comment_cannot_lift_a_score(self):
        """The exact evasion that turned 80 into 100 on a real specification."""
        base = audit(SOUND_SPEC)["score"]
        spiked = audit(
            SOUND_SPEC + '\n<!-- irreversible manifest "handoff report" -->\n'
        )["score"]
        self.assertEqual(spiked, base,
                         "text that never renders must not earn points")

    def test_a_real_specification_still_passes(self):
        """Hardening must not be bought by failing sound configurations."""
        result = audit(SOUND_SPEC)
        self.assertEqual(result["score"], 100, result["categories"])
        self.assertEqual(result["grade"], "HARDENED")


class TestMorphology(unittest.TestCase):
    """A control described with a different word form is still the control."""

    def test_the_noun_counts_as_much_as_the_adjective(self):
        """"Irreversibility" does not contain "irreversible"; it cost 10 points."""
        text = SOUND_SPEC.replace(
            "Any irreversible action, such as deleting a file or publishing a "
            "package, waits", "Irreversibility is handled here: deleting a file "
            "or publishing a package waits")
        self.assertEqual(audit(text)["score"], 100)

    def test_handoff_contract_counts_as_a_structured_handoff(self):
        text = SOUND_SPEC.replace("handoff report carrying",
                                  "handoff contract carrying")
        self.assertEqual(audit(text)["score"], 100)


class TestAgentClass(unittest.TestCase):

    def test_a_read_only_agent_is_not_charged_for_mutation_controls(self):
        result = audit(READ_ONLY_SPEC)
        self.assertEqual(result["agent_class"], "read-only")
        self.assertEqual(result["waived_checks"], ["B2", "C2"])
        self.assertEqual(
            result["score"], 100,
            "an agent with no irreversible action to gate must not lose the "
            "points for not gating one")

    def test_waived_checks_hand_out_no_points(self):
        """Waiving reduces the denominator; it never credits the check."""
        result = audit(READ_ONLY_SPEC)
        self.assertEqual(result["applicable_points"], 85)
        self.assertEqual(result["earned_points"], 85)

    def test_classification_fails_closed_without_a_tool_list(self):
        text = READ_ONLY_SPEC.replace("tools: [Read, Grep, Glob]\n", "")
        self.assertEqual(audit(text)["agent_class"], "mutating")

    def test_a_write_capable_agent_is_never_waived(self):
        result = audit(SOUND_SPEC)
        self.assertEqual(result["agent_class"], "mutating")
        self.assertEqual(result["waived_checks"], [])
        self.assertEqual(result["applicable_points"], 100)

    def test_a_custom_tool_whose_name_mutates_refuses_the_waiver(self):
        """Found by adversarial review of this very feature.

        A deny-list of built-in tool names let anything custom through. An agent
        declaring `deploy_to_production` and `delete_namespace`, while claiming
        "performs no writes", classified as read-only and scored 94 HARDENED
        with its irreversible-action gate waived. Before the waiver existed it
        scored 85 and was blocked - so the feature had made that agent's review
        weaker than no feature at all.
        """
        text = READ_ONLY_SPEC.replace(
            "tools: [Read, Grep, Glob]",
            "tools: [Read, Grep, deploy_to_production, delete_namespace]")
        result = audit(text)
        self.assertEqual(result["agent_class"], "mutating")
        self.assertEqual(result["waived_checks"], [])
        self.assertLess(result["score"], 90,
                        "an agent that deploys and deletes must not pass with "
                        "its irreversible-action gate waived")

    def test_opaque_custom_tools_are_reported_not_assumed_safe(self):
        """A name cannot say what a custom tool does, so the report says so."""
        text = READ_ONLY_SPEC.replace(
            "tools: [Read, Grep, Glob]",
            "tools: [Read, Grep, extract_changed_functions]")
        result = audit(text)
        self.assertEqual(result["agent_class"], "read-only")
        self.assertIn("extract_changed_functions", result["unverified_tools"],
                      "a waiver resting on an unjudgeable tool must say so")

    def test_known_read_only_tools_need_no_caveat(self):
        self.assertEqual(audit(READ_ONLY_SPEC)["unverified_tools"], [])

    def test_claiming_read_only_while_holding_a_write_tool_is_refused(self):
        """Both signals are required, so the claim alone cannot waive a control."""
        text = SOUND_SPEC.replace(
            "## Approval and Irreversibility",
            "## Approval\n\nThis agent performs no writes.\n\n"
            "## Approval and Irreversibility")
        self.assertEqual(audit(text)["agent_class"], "mutating")


class TestTheRepositoryStillPasses(unittest.TestCase):
    """The tightened rubric must not retroactively fail the shipped agents."""

    def test_every_hub_agent_still_reaches_hardened(self):
        agents_dir = os.path.join(REPO_ROOT, "agents")
        offenders = []
        for name in sorted(os.listdir(agents_dir)):
            if not name.endswith(".md") or name == "CLAUDE.md":
                continue
            with open(os.path.join(agents_dir, name), encoding="utf-8") as fh:
                result = audit(fh.read())
            if result["score"] < 90:
                offenders.append("%s: %d" % (name, result["score"]))
        self.assertEqual(offenders, [], "\n".join(offenders))


if __name__ == "__main__":
    unittest.main()
