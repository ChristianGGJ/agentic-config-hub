HUB-TLG-106 is finished and the acceptance command passes. I did not run the full `unittest` suite. Your note said sibling work may fail it, and the acceptance command is the measure.

The six scripts now have 0 script-contract errors, with C3 and C4 fixed. 4 C7 warnings remain on those scripts, which the spec allows.

**C4, ASCII output**
- Box-drawing characters and em dashes became `-`.
- The arrow became `->`.
- The check marks became `[OK]`, `[WARN]` and `[FAIL]`.
- The four emoji in `rag_pipeline_designer.py` became `[COST]`, `[COMPONENTS]`, `[DIAGRAM]` and `[CONFIG]`.

**C3, `--json` on all six tools**
- **`log_results.py`:** `--json` prints the experiment, domain or dashboard data. With `--output` it writes the file and prints `{"written": ...}`.
- **`run_experiment.py` and `setup_experiment.py`:** `--json` captures the normal text output and prints one JSON object. On failure it prints `{"error": ...}` with the same exit code as text mode. Setup with missing arguments exits 2.
- **`chunking_optimizer.py`, `rag_pipeline_designer.py` and `retrieval_evaluator.py`:** `--json` prints the full result object. I added `design_to_dict()` to `rag_pipeline_designer.py`, and `save_design()` now uses it. In JSON mode the progress prints are redirected so stdout stays a single JSON value.

The new test file runs every script as a subprocess in a temporary directory. That directory is also `HOME`, so a real `~/.autoresearch` can't leak in.

**Not checked:** I did not run the setup tool's branch-creating path (`create_branch`) or a real `run_experiment` evaluation. The test uses `--list` and `--dry-run`, so those paths are unexercised.

**Checks run**
- `py -B planning/hub-tooling-fixes/checks/HUB-TLG-106.py`: exit 0 (expected 0). Parts A to E all pass.
- Part D: against the current scripts the test exits 0. Against the baseline it fails (22 failures, 1 error).
- `py -B tests/test_skill_cli_research_rag.py`: passed, 19 tests, run on its own before the final fix to `rag_pipeline_designer.py`. Acceptance part C re-ran it afterwards and it passed.
- `py -B scripts/script_contract_linter.py <7 files> --strict`: exit 0 (expected 0).

**Deviations:** none. I wrote only the 7 granted paths and used no git commands.

**Open risks**
- LOW, owner cs-tooling-engineer: `setup_experiment.py` still writes em dashes into the generated `program.md` and `.gitignore` files. They only reach files, not stdout, so I left them to keep the generated content unchanged. It shows up as C7 warnings.

**Awaiting a human order:** none.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-106", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "skills/autoresearch-agent/scripts/log_results.py", "sha256": "13eb1488976b2e40ca804aa091e77c582bd9022c1680e9ad94529564174f9d73"}, {"path": "skills/autoresearch-agent/scripts/run_experiment.py", "sha256": "9393c03f79fba72c8c9ab1c05069e1c235dbdd47e8b912cc3e5e082d1c899bc1"}, {"path": "skills/autoresearch-agent/scripts/setup_experiment.py", "sha256": "60dc6fdc282c99b9c7ce2fdac18150b37dd79f38c97e63b7bb766cf7e7bc44d2"}, {"path": "skills/rag-architect/scripts/chunking_optimizer.py", "sha256": "fea40326add0765b8f78a20cd5b0b8947adc6a94abc9fc7ced3ec3509226e59f"}, {"path": "skills/rag-architect/scripts/rag_pipeline_designer.py", "sha256": "5f780a5d8d9026be36bfce156cf3d782f0ef8a8e16e22bdcc2047c98682bf4b9"}, {"path": "skills/rag-architect/scripts/retrieval_evaluator.py", "sha256": "7eac075aae68deec0a546b8fdd4ba9a1681ecad0d399aeb004ab10e2b7b5ca2d"}, {"path": "tests/test_skill_cli_research_rag.py", "sha256": "5f63f3001db2fab85e59927f2ef88cd7b4a9e2f607b97e8045d0417636ac6fd2"}], "checks_run": [{"command": "py -B planning/hub-tooling-fixes/checks/HUB-TLG-106.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py tests/test_skill_cli_research_rag.py skills/autoresearch-agent/scripts skills/rag-architect/scripts --strict", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS", "reason": "no C1 finding in this item"}], "deviations": [], "open_risks": [{"risk": "setup_experiment.py still writes em dashes into generated program.md and .gitignore files (file output only, C7 warnings)", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```