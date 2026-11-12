HUB-AGT-843 Phase 4 is done, and `success_predicate` fired. `py -B planning/paradigm-convergence/checks/HUB-AGT-843.py --child` exits 0 with A1-A6 PASS and A7 skipped by design. I wrote only the five scope files.

**Summary of changes**
- **SEC841-01:** the resume test in `work-classes-pack-template.md` now matches the contract. Someone who was not in the session can finish the item from the owner's request and the version-control diff alone, and work that needs the session's reasoning fails.
- **SEC841-03:** the same file now says discovery may raise a class and never lowers one without the owner. File count, command count and todo-list length never decide a class. An item the orchestrator owns is never class S. The class S gate is the owner's reply to an inline manifest, recorded in the words of record, and the party that delegated the work re-runs the acceptance, never the executor.
- **SEC841-04:** `operating-envelope-template.md` has no "clearly safe" escape. Any exit signal enters the minimal-risk condition, and a row's "Response" may only add steps before the stop.
- **SEC841-11:** the verdict placeholder in `ecosystem-handoff-template.md` is now `PASS / PASS_WITH_RISKS / FAIL / not required`.
- **SEC841-02:** the `author-components` rollback in `workflows/design-ecosystem.md` now deletes only the newly created files the approved manifest lists. Restoring a modified file is an action awaiting the owner's order. Step ids, `type`, `irreversible`, `requires_approval` and `depends_on` are unchanged. `hitl_gate_validator.py --json` on the workflow returns `"result": "PASS"`.
- **SEC841-13:** Step 3 of `commands/scaffold-ecosystem.md` runs the validator with `--json` and tells the reader to read the `result` key, because the validator exits 0 even on FAIL.

**Files written (sha256)**
- `skills/agentic-system-architect/assets/work-classes-pack-template.md`: ca7baae5b97bbffa842e0fd379754d08c30c407981006fd1894efd3bf5f64759
- `skills/agentic-system-architect/assets/operating-envelope-template.md`: 1580a07340fe8411730a29f78b11125e115c55dd83b8f7c6cfe16fafb9362f4c
- `skills/agentic-system-architect/assets/ecosystem-handoff-template.md`: d31e64042ca7e132d2dc2661b082c500b871e15766facdbe6d171ada5251bba9
- `workflows/design-ecosystem.md`: 71c32bc2031de6bedfecacaa74697f918d3b312cd9a292ac941fb77e527784e8
- `commands/scaffold-ecosystem.md`: b8a64e4fb56e3ee16da0d8cb03e9e2e767548fd962440987d03e3e7a2cba5f7a

**Acceptance:** A1-A6 PASS. A7 (`python scripts/validate_repo.py`) is NOT_APPLICABLE for the child because the spec makes it parent-only.

**Deviations:** none.

**Open risks**
- LOW, owner cs-agentic-system-architect: I ran `hitl_gate_validator.py` only on the workflow. The parent should run it on the scaffold command's real input during the A7 `validate_repo.py` pass.

```json
{"envelope_version": "1.0", "work_item": "HUB-AGT-843", "producer": "cs-agent-designer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "skills/agentic-system-architect/assets/work-classes-pack-template.md", "sha256": "ca7baae5b97bbffa842e0fd379754d08c30c407981006fd1894efd3bf5f64759"}, {"path": "skills/agentic-system-architect/assets/operating-envelope-template.md", "sha256": "1580a07340fe8411730a29f78b11125e115c55dd83b8f7c6cfe16fafb9362f4c"}, {"path": "skills/agentic-system-architect/assets/ecosystem-handoff-template.md", "sha256": "d31e64042ca7e132d2dc2661b082c500b871e15766facdbe6d171ada5251bba9"}, {"path": "workflows/design-ecosystem.md", "sha256": "71c32bc2031de6bedfecacaa74697f918d3b312cd9a292ac941fb77e527784e8"}, {"path": "commands/scaffold-ecosystem.md", "sha256": "b8a64e4fb56e3ee16da0d8cb03e9e2e767548fd962440987d03e3e7a2cba5f7a"}], "checks_run": [{"command": "py -B planning/paradigm-convergence/checks/HUB-AGT-843.py --child", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B skills/agentic-system-architect/scripts/hitl_gate_validator.py workflows/design-ecosystem.md --json", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "NOT_APPLICABLE", "reason": "parent-only per spec; child runs the check with --child, which skips A7"}], "deviations": [], "open_risks": [{"risk": "hitl_gate_validator was run only on the workflow, not on the scaffold command's real input", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```