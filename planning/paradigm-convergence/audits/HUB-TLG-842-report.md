## Summary
HUB-TLG-842 is done: SEC841-05, 06, 07 and 10 are fixed in the scaffolder and its test. `HUB-TLG-842.py --child` exits 0 with A1-A5 PASS, and A6 is skipped in child mode.

- **`--force` (S1):** an existing `MANIFEST.md` or `HANDOFF.md` is kept byte for byte. Both are left out of the `--json` `created` list and named "Kept (existing, not overwritten)" in the text output. Without `--force`, an existing target still exits 1 and writes nothing. A first run writes both files as before. I updated the `--force` help text and the module docstring.
- **Pack pointers (S2):** the generated `context/README.md` lists `work-classes.md` and `operating-envelope.md`, one line each. The example agent names both in HITL Gates and in Boundary Control. The example workflow names both in Design Notes.
- **Workflow rollback (S2):** the `implement` step's `rollback` is now "delete the files the approved manifest lists; any version-control write awaits the owner order". It is still a non-null string, and no git command name remains in the generated agent or workflow.
- **Tests:** 7 new methods, 14 in total, with every existing test kept. They cover:
  - an existing target without `--force`;
  - `--force` keeping a filled `MANIFEST.md` and `HANDOFF.md` (CRLF bytes included) while rewriting `README.md`;
  - the kept files named in the text output;
  - `--force` on a first run writing all 12 files;
  - no `../`, `spawn-contract`, `ecosystems/` or `agentic/` in any generated file;
  - both packs named in the three generated files;
  - no "git " in the generated agent or workflow.

## Files written
- `skills/agentic-system-architect/scripts/ecosystem_scaffolder.py`: sha256 `f0d460d04f16150713987c318db77c6e99493830cd7250568d60d0c2e90e2a3f`
- `tests/test_ecosystem_scaffolder.py`: sha256 `3cdd2c1487b94a3ec6b89d595475e7fb9f18e3d1c8e1fd344160313132639d80`

## Checks run
- `py planning/paradigm-convergence/checks/HUB-TLG-842.py --child`: exit 0, pass is 0.
- Observation, run into a scratch directory outside the repo (removed afterwards):
  - `py -B skills/agentic-system-architect/scripts/ecosystem_scaffolder.py obs-eco --output <scratch>`: exit 0.
  - `py -B skills/agentic-system-architect/scripts/loop_auditor.py <scratch>/obs-eco/agents/example-agent.md --min-score 90`: exit 0.
  - `py -B skills/agentic-system-architect/scripts/hitl_gate_validator.py <scratch>/obs-eco/workflows/example-workflow.md --json`: result PASS.
- `py -B scripts/script_contract_linter.py <scaffolder> <test> --strict`: exit 0. This also runs inside A5.
- `py -B planning/paradigm-convergence/checks/HUB-TLG-841.py --child`: exit 0, run inside A5.
- I did not run the full `unittest` suite or `validate_repo.py`. A6 is the parent's row (D-ESC-1).

## Acceptance
- A1: PASS
- A2: PASS
- A3: PASS
- A4: PASS
- A5: PASS
- A6: NOT_APPLICABLE (parent only; skipped in `--child` mode)

## Deviations
None.

## Open risks
- SEC841-12 (LOW, owner: cs-agentic-system-architect): left unchanged as the spec says. The 8 embedded files have LF line endings on Windows. The parent discloses it in the handoff.
- Process note (LOW, no owner needed): my first test-file edit corrupted two string literals through shell escaping. I fixed it within the grant, and the linter and tests now pass.
- Process note (LOW, no owner needed): one early shell call hung on a stray `cat` waiting for stdin, and a background job for that call may still be lingering. It writes nothing in the repo. The call count is well under the 40-call budget.

## Awaiting a human order
No git write was run. Committing the two files is the owner's order.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-842", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "skills/agentic-system-architect/scripts/ecosystem_scaffolder.py", "sha256": "f0d460d04f16150713987c318db77c6e99493830cd7250568d60d0c2e90e2a3f"}, {"path": "tests/test_ecosystem_scaffolder.py", "sha256": "3cdd2c1487b94a3ec6b89d595475e7fb9f18e3d1c8e1fd344160313132639d80"}], "checks_run": [{"command": "py planning/paradigm-convergence/checks/HUB-TLG-842.py --child", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B skills/agentic-system-architect/scripts/ecosystem_scaffolder.py obs-eco --output <scratch>", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B skills/agentic-system-architect/scripts/loop_auditor.py <scratch>/obs-eco/agents/example-agent.md --min-score 90", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B skills/agentic-system-architect/scripts/hitl_gate_validator.py <scratch>/obs-eco/workflows/example-workflow.md --json", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py skills/agentic-system-architect/scripts/ecosystem_scaffolder.py tests/test_ecosystem_scaffolder.py --strict", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "NOT_APPLICABLE", "reason": "parent-only row; skipped in --child mode per decision D-ESC-1"}], "deviations": [], "open_risks": [{"risk": "SEC841-12: the 8 embedded files have LF line endings on Windows (left unchanged by spec)", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```