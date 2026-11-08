## Summary
HUB-TLG-811 audit cycle 2: F1, F7, F8 and F10 of HUB-SEC-811 are fixed. `py planning/paradigm-convergence/checks/HUB-TLG-811.py --child` exits 0, with A1-A6, A9-A12 PASS. A7 and A8 were skipped by `--child`, so I did not run them. `spawn_prompt_auditor.py`, `briefing_lib.py` and the config are untouched.

- **F1 (scope by heading):** the builder now finds the scope with `lib.find_section(spec_text, "1. Scope")`. The heading comes from the optional config key `spec_scope_section`, which defaults to `1. Scope`, so I did not need to edit the config. It no longer uses "the first section containing the label". A scope line pasted into section 0 grants nothing.
- **F8 (heading in section 0):** the builder refuses with exit 2, naming section 0, when section 0's quote contains a heading line beyond its own. It also refuses when the next heading in the spec sits at a higher level than section 0, which is what a pasted `# heading` does and why it would truncate the owner's words. It reads the section name from the optional key `spec_original_section`, default `0. Original request`.
- **F7 and F10 (SKILL.md and tests):** SKILL.md now says that scope is taken by heading and never by position, that a heading in section 0 is refused, and that a spec written `before section 0` existed is refused until section 0 is added. It also names `--out` (or `--json`) as the channel that keeps the owner's words byte for byte, and says stdout is ASCII-folded. A new non-ASCII test proves byte equality through `--out`.
- **Tests:** three new tests in `tests/test_subagent_briefing.py`, one each for F1, F8 and F7. The briefing suite went from 42 to 50 tests. I did not check each new test against the old builder myself; the check script's A10 and A12 rows were already proven FAIL on the cycle-1 files.

## Files written (sha256)
- `skills/subagent-briefing/scripts/spawn_brief_builder.py`: 634dca4076e41988bf9711a89752a6e22489dc51201db9f04459bc08ca86314d
- `skills/subagent-briefing/SKILL.md`: f3c50928517501686c2410128f5ad54ca701e11ae3bc8911bfb30c22f5a56435
- `tests/test_subagent_briefing.py`: 60f598a496a67a3932d72be630ebd3e314265ac7de2add5d9002ea0af81c5a80

## Checks run
- `py planning/paradigm-convergence/checks/HUB-TLG-811.py --child` exited 0; pass is 0.
- Inside it, the script contract linter `--strict` on the three scripts and the test file passed (A6), and the briefing suite is green (A5).
- I did not run the full `unittest discover` or `validate_repo.py`. A7 and A8 were skipped by `--child`, and ARC-812b registration drift is expected for the generated copies.

## Acceptance
A1, A2, A3, A4, A5, A6, A9, A10, A11 and A12 are PASS. A7 and A8 are NOT_APPLICABLE in `--child` mode, and the parent runs them after the recompile.

## Deviations
None. I wrote no generated copies and ran no git write.

## Open risks
- Low, owner cs-agentic-system-architect: the generated copies in `.claude/skills/` and `.agents/skills/` drift until ARC-812b.

## Awaiting a human order
None.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-811", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "skills/subagent-briefing/scripts/spawn_brief_builder.py", "sha256": "634dca4076e41988bf9711a89752a6e22489dc51201db9f04459bc08ca86314d"}, {"path": "skills/subagent-briefing/SKILL.md", "sha256": "f3c50928517501686c2410128f5ad54ca701e11ae3bc8911bfb30c22f5a56435"}, {"path": "tests/test_subagent_briefing.py", "sha256": "60f598a496a67a3932d72be630ebd3e314265ac7de2add5d9002ea0af81c5a80"}], "checks_run": [{"command": "py planning/paradigm-convergence/checks/HUB-TLG-811.py --child", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "NOT_APPLICABLE", "reason": "skipped in --child mode (D-ESC-1); parent runs after recompile"}, {"row": "A8", "result": "NOT_APPLICABLE", "reason": "skipped in --child mode (D-ESC-1); parent runs after recompile"}, {"row": "A9", "result": "PASS"}, {"row": "A10", "result": "PASS"}, {"row": "A11", "result": "PASS"}, {"row": "A12", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "generated skill copies drift until ARC-812b recompile", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```