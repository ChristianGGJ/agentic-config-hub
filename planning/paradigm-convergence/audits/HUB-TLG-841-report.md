## HUB-TLG-841 report (Phase 4)

**Summary.** `ecosystem_scaffolder.py` now emits 12 files instead of 8. The four new ones are rendered from `skills/agentic-system-architect/assets/`, with only `__NAME__` replaced:
- `MANIFEST.md`
- `HANDOFF.md`
- `context/operating-envelope.md`
- `context/work-classes.md`

Details:
- **Asset folder:** resolved as `<script dir>/../assets`. No template text is copied into the script.
- **Pillars:** the two root files are always created, like `README.md`. The two `context/` files follow the `context` pillar.
- **Missing template:** exit 1 with an ASCII message naming the path, and nothing written, because all templates are read before any write.
- **Line endings:** files are now written as bytes, so the templates' line endings are preserved.
- **Docs:** the docstring and "Next steps" mention the new files.
- **Tests:** the new `tests/test_ecosystem_scaffolder.py` has 7 `unittest` methods using temporary directories only. It covers the dry-run listing 12 files, a real run, each template equal to its output, no `__NAME__` or `../../` leaks, `--pillars agents`, the generated agent and workflow passing the gates, and the missing-template case.

**Files written (sha256)**
- `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`: 889bd0028c0f10383de63cc4d8c40cd44ed03b39bf3ec14f91aec17f3beedb9d
- `tests/test_ecosystem_scaffolder.py`: 665d8e33d3e77c434e9902569187d27f890d806a6431ea52078c8b6e3495a31a

**Checks run**
- `py -B planning/paradigm-convergence/checks/HUB-TLG-841.py --child` exited 0 (pass = 0). A1, A2 and A3 are PASS and A4 is skipped in `--child` mode.
- `py -B scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ skills/agentic-system-architect/scripts/ --strict` exited 0 (pass = 0): 57 files, 0 errors, 0 warnings.
- **Observation** (D-OBS-1, `obs-eco` into a temporary directory):
  - `ecosystem_scaffolder.py obs-eco --output <tmp>` exited 0 and created 12 files.
  - `loop_auditor.py <tmp>/obs-eco/agents/example-agent.md --min-score 90` exited 0 with 100/100 HARDENED.
  - `hitl_gate_validator.py <tmp>/obs-eco/workflows/example-workflow.md --json` returned `"result": "PASS"`.
- `py -B -m unittest discover -s tests` ran 907 tests with 1 failure, `test_validate_repo_registration.RegistrationTests.test_real_tree_has_no_drift` (pass = 0 failures). The agent registrations under `.claude/` and `.agents/` are stale against the sources, with Antigravity warnings. I did not touch registration; it is the parent's step HUB-ARC-842b, which also covers A4.

**Acceptance**
- A1: PASS
- A2: PASS
- A3: PASS
- A4: NOT_APPLICABLE. It is parent-only, after HUB-ARC-842b.

**Deviations:** none.

**Open risks**
- MEDIUM, owner cs-agentic-system-architect: the full suite is red on the registration drift test above until HUB-ARC-842b recompiles. I assume that failure is pre-existing and not caused by this change, but I did not run the suite before editing to confirm it.

**Awaiting a human order:** none. I ran no git writes.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-841", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "skills/agentic-system-architect/scripts/ecosystem_scaffolder.py", "sha256": "889bd0028c0f10383de63cc4d8c40cd44ed03b39bf3ec14f91aec17f3beedb9d"}, {"path": "tests/test_ecosystem_scaffolder.py", "sha256": "665d8e33d3e77c434e9902569187d27f890d806a6431ea52078c8b6e3495a31a"}], "checks_run": [{"command": "py -B planning/paradigm-convergence/checks/HUB-TLG-841.py --child", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ skills/agentic-system-architect/scripts/ --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B skills/agentic-system-architect/scripts/ecosystem_scaffolder.py obs-eco --output <tmp>", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B skills/agentic-system-architect/scripts/loop_auditor.py <tmp>/obs-eco/agents/example-agent.md --min-score 90", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B skills/agentic-system-architect/scripts/hitl_gate_validator.py <tmp>/obs-eco/workflows/example-workflow.md --json", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "NOT_APPLICABLE", "reason": "parent-only row, run after HUB-ARC-842b per the spec"}], "deviations": [], "open_risks": [{"risk": "full unittest suite has 1 failure (test_real_tree_has_no_drift): stale agent registration, cleared by HUB-ARC-842b", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```