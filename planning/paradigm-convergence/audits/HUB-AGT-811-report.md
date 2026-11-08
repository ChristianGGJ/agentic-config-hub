HUB-AGT-811: A1-A7 PASS, A8 FAIL. A8 fails on `validate_repo.py` and I judge the cause to be outside this item, but I did not prove it. Acceptance command `py planning/paradigm-convergence/checks/HUB-AGT-811.py` exits 1 (RESULT: FAIL, only because of A8).

**1. Summary.** I added the verbatim original-request section, the S# table, the `Proves` column and the testing-cardinality rule to the template. I added the cardinality rule to the skill's Phase 4 as well.
- `templates/work-item-spec.md`: new `## 0. Original request` between the field table and `## 1. Scope`. It requires a verbatim, immutable, dated quote, one per order. A changed order is appended as a new quote. A conflict between section 0 and section 2 is escalated, and section 0 wins. It has the S# table with header `| S# | Owner's words (verbatim quote) | Requirement derived for this item |`, and placeholder rows.
- The section 3 table header is now `| # | Proves | Criterion (machine-checkable) | Check |`. The placeholder rows use `S1` and `guard`.
- The cardinality rule is in the section 3 guidance of the template.
- `skills/spec-driven-workflow/SKILL.md`: the cardinality rule is item 5 of "Phase 4: Generate Tests".
- The skill file gained no non-ASCII lines and no hub-path references.
- Every rule is in my own words.

**2. Files written (sha256).**
- `templates/work-item-spec.md`: `6f74506c61ec5ff7c060fb577264af70b60908622f673f468a39878c5c713f0b`
- `skills/spec-driven-workflow/SKILL.md`: `ae8bb8c096f81e386f872e79b373633028c981b2518fc7780fb2f5fdae1a53c2`

**3. Checks run.**
- `py planning/paradigm-convergence/checks/HUB-AGT-811.py`: exit 1; a pass is exit 0. A1-A7 PASS, A8 FAIL.
- `py scripts/validate_repo.py`: exit 1; a pass is exit 0. FAIL lines are `agents/cs-agent-designer.md`, `agents/cs-agentic-system-architect.md` and `registration`.
  - The output I saw for `cs-agentic-system-architect.md` lists W-RESIDUAL warnings about the antigravity harness.
  - I did not read the error for `agents/cs-agent-designer.md`, `registration` or the full architect failure.
  - Every `skills/spec-driven-workflow` script check passes.
  - Nothing in the output mentions the two files I wrote.
- The first A5 run failed because "no other cases" wrapped across two lines in the template. I fixed it and A5 now passes.

**4. Acceptance.**
- A1: PASS
- A2: PASS
- A3: PASS
- A4: PASS
- A5: PASS
- A6: PASS
- A7: PASS
- A8: FAIL. `validate_repo.py` exits 1, and the failures are agent-file and registration checks. `agents/` and `.claude` / `.gemini` generation are out of my scope, and git status already showed `.gemini/compiled_subagents.json` deleted before I started. I did not run the validator on a clean tree, so I cannot rule out my edits as a contributing cause.

**5. Deviations.** None. I wrote only the two granted files.

**6. Open risks.**
- HIGH, owner cs-agentic-system-architect: A8 is red. Someone needs to read the validator errors, in particular `registration`, and either fix them or confirm they predate this item. Then the parent should re-run the acceptance command.
- LOW, owner cs-tooling-engineer: `PHASE 4` item 5 in the skill is numbered inside an existing list. The briefing tooling (HUB-TLG-811) should quote the template section by heading, not by line.

**7. Awaiting a human order.** None. I did no git writes.

```json
{"envelope_version": "1.0", "work_item": "HUB-AGT-811", "producer": "cs-agent-designer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "escalation_trigger", "files_written": [{"path": "templates/work-item-spec.md", "sha256": "6f74506c61ec5ff7c060fb577264af70b60908622f673f468a39878c5c713f0b"}, {"path": "skills/spec-driven-workflow/SKILL.md", "sha256": "ae8bb8c096f81e386f872e79b373633028c981b2518fc7780fb2f5fdae1a53c2"}], "checks_run": [{"command": "py planning/paradigm-convergence/checks/HUB-AGT-811.py", "exit_code": 1, "expected_exit_code": 0}, {"command": "py scripts/validate_repo.py", "exit_code": 1, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "PASS"}, {"row": "A8", "result": "FAIL", "reason": "validate_repo.py exits 1 on agents/cs-agent-designer.md, agents/cs-agentic-system-architect.md and registration; I did not read all the errors or run it on a clean tree, and none of the output mentions the two granted files"}], "deviations": [], "open_risks": [{"risk": "A8 red: validate_repo.py fails on agent files and registration, outside this item's scope; cause not isolated", "severity": "HIGH", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```