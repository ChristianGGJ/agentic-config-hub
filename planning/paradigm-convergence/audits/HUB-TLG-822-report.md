HUB-TLG-822 Phase 4 is done. The acceptance command `py planning/paradigm-convergence/checks/HUB-TLG-822.py` exits 0 with A1-A7 all PASS.

**1. Summary.** I changed only `tests/test_stale_rules.py`:
- REQUIRED now carries the eight new clause rows, and all earlier rows are kept.
- HTML comments are stripped before REQUIRED matching, so a clause kept only in a comment is reported missing.
- The Change Log exemption now covers only a line starting with `|` inside a `## Change Log` section. Prose under the log, a line after the log table, and a line under a `###` heading in the log are all checked. Headings inside fenced code blocks are ignored when finding the section.
- The `S1-S8` row also covers `skills/**/*.md`, `skills/**/*.json` and `workflows/*.md`. Globs are expanded with `recursive=True`, which `_mirror()` uses too.
- A FORBIDDEN glob that matches no file is now a finding that names the glob.
- The docstring is updated and keeps "proves text, not compliance".
- I added six RED tests and renamed the old `test_change_log_is_exempt` to `test_change_log_table_row_is_exempt`, with its assertion unchanged:
  - stale prose in or after the Change Log
  - a heading inside a fence not ending the log
  - a required clause only in a comment
  - a stale literal in a skill and in a workflow
  - a zero-match glob
- `scan(ROOT) == []` still holds.

**2. Files written.**
- `tests/test_stale_rules.py`, sha256 `b751b0f0d655a15e3c4c17e33b8fd5066e81ce15a08da8619aea67fbc6c48c6f`.

**3. Checks run.**
- The acceptance command exits 0 (pass is 0).
- `py -B scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ --strict` exits 0, with 51 files, 0 errors and 0 warnings (pass is 0).
- The spec's A6 and A7 run inside the acceptance script and PASS: the module test, the linter on the file, and `python -m unittest discover -s tests`.
- I did not run `python scripts/validate_repo.py` separately.

**4. Acceptance.** A1 PASS, A2 PASS, A3 PASS, A4 PASS, A5 PASS, A6 PASS, A7 PASS.

**5. Deviations.** None. The scratch files I used (`edit.py`, `fix.py` and `tail.txt` in the scratchpad directory) are outside the repository.

**6. Open risks.**
- LOW, owner cs-tooling-engineer: the file's line endings. Git warns that LF will become CRLF at its next touch. I did not change the file's EOL convention.
- LOW, owner cs-tooling-engineer: the new test globs expand `skills/**` on every `setUp()` (via `_mirror`), which copies the skills `.md` and `.json` files into a temp directory. The cost is small, and the suite passes.

**7. Awaiting a human order.** None. No git write was run.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-822", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "tests/test_stale_rules.py", "sha256": "b751b0f0d655a15e3c4c17e33b8fd5066e81ce15a08da8619aea67fbc6c48c6f"}], "checks_run": [{"command": "py planning/paradigm-convergence/checks/HUB-TLG-822.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py scripts/ mcp_servers/ tests/ --strict", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "Git warns LF will be replaced by CRLF on the next touch of tests/test_stale_rules.py; EOL convention not changed", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "_mirror() now copies skills/**/*.md and skills/**/*.json into a temp directory on every test setUp, which adds a little test runtime", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```