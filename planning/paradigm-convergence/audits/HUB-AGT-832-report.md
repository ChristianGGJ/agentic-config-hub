HUB-AGT-832 report (Phase 4)

1. Summary: Made the two scoped edits for HUB-AGT-832. Both match contract 1.5.1 on class S. I did not touch frontmatter or any other paragraph or row.
 - agents/cs-agentic-system-architect.md: the "On return - the half that matters." paragraph now says a class S item is not sent to cs-agent-security-auditor and closes on the re-run of the acceptance command (context/spawn-contract.md section 11, D-4).
 - templates/work-item-spec.md: the Work class row now says "class S needs sections 0 to 3 and never applies to an item the orchestrator owns". The old wording is gone.

2. Files written (sha256):
 - agents/cs-agentic-system-architect.md: dd3de5ca09a15b4d3334c906505c68f3a02f2f132a75a5e59f6f14802888299a
 - templates/work-item-spec.md: 386d470ba380f1a3c26a6d1f26c7feb915af442f82d0f59b653ccfb59d849bc7

3. Checks run:
 - `py -B planning/paradigm-convergence/checks/HUB-AGT-832.py --child`: exit 0 (pass is 0).
 - `loop_auditor.py agents/cs-agentic-system-architect.md --min-score 90`: exit 0, score 100/100 HARDENED.
 - Earlier checks HUB-AGT-821/822/823/824/831, run inside the A3 check: all exit 0.

4. Acceptance:
 - A1: PASS.
 - A2: PASS.
 - A3: PASS.
 - A4: NOT_APPLICABLE. It is parent-only, runs after HUB-ARC-834, and was skipped in --child mode.

5. Deviations: none.

6. Open risks:
 - LOW, owner cs-agentic-system-architect: the generated registration copies (.claude/agents, .agents) are stale until step HUB-ARC-834 recompiles them.
 - LOW, owner cs-agentic-system-architect: the architect's return step is observed at the next class-S journey, not in this wave (the spec's Observation row names the parent as runner).

7. Awaiting human order: none. I ran no git writes.

```json
{"envelope_version": "1.0", "work_item": "HUB-AGT-832", "producer": "cs-agent-designer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "agents/cs-agentic-system-architect.md", "sha256": "dd3de5ca09a15b4d3334c906505c68f3a02f2f132a75a5e59f6f14802888299a"}, {"path": "templates/work-item-spec.md", "sha256": "386d470ba380f1a3c26a6d1f26c7feb915af442f82d0f59b653ccfb59d849bc7"}], "checks_run": [{"command": "py -B planning/paradigm-convergence/checks/HUB-AGT-832.py --child", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B skills/agentic-system-architect/scripts/loop_auditor.py agents/cs-agentic-system-architect.md --min-score 90", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "NOT_APPLICABLE", "reason": "parent-only check, runs after HUB-ARC-834; skipped in --child mode per decision D-ESC-1"}], "deviations": [], "open_risks": [{"risk": "Generated registration copies (.claude/agents, .agents) stale until HUB-ARC-834 recompiles", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "Architect return step observed at next class-S journey, not this wave", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```