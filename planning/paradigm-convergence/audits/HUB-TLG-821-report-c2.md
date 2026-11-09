HUB-TLG-821 cycle 2 (spec r2): `verdicts` now counts auditor verdicts only. The full acceptance command exits 0 with A1-A8 PASS. I declare success_predicate.

**What changed**
- `scripts/friction_bench.py`:
  - A new `ITEM_FILE_RE` matches `^(.*-SEC-\d+)(-c\d+)?-(verdict|report)\.md$`.
  - Files are grouped by (item id, cycle).
  - Per group the tool reads `-verdict.md` if it exists, else `-report.md`, and classifies the first line starting `VERDICT:` by its first token. `PASS_WITH_RISKS` is not `PASS`.
  - Evidence, attachment, brief and prompt-audit files never match, so they never count.
  - `verdicts` is `n/a` when no item has such a line.
  - The docstring describes the new rule.
  - No other metric changed.
- `tests/test_friction_bench.py`:
  - Added `test_verdicts_count_auditor_items_once_per_cycle`. It covers a report plus verdict pair counting once, a `-c2` cycle counting separately, and evidence, attachment, brief and prompt-audit files with VERDICT lines not counting.
  - I also had to change the fixtures and expected counts of the existing `test_verdicts_classified_by_first_token`, because r1's `a.md` and `b.md` fixtures cannot produce a verdict under r2. It now uses `X-SEC-n-verdict.md` files with the same expected result, `{PASS: 1, PASS_WITH_RISKS: 1, FAIL: 1}`. Its intent is unchanged, but its assertion text and fixtures differ, so please check that edit.

**Files written (sha256)**
- scripts/friction_bench.py: bf11b69903e144332c5c1b79f9f5d6e6cee60795fb2718a92886474dac9f7526
- tests/test_friction_bench.py: a493be39e8034098509974e344e3457a5c8249a5ee07dbeae4cbb549162ecbdc

**Checks run**
- `py planning/paradigm-convergence/checks/HUB-TLG-821.py` exited 0 (pass is 0). A1-A8 all PASS: the tests are green, the script contract `--strict` has zero findings on both files, and the full unittest suite is green. On the real `planning/` it measured 15 engagements with child turns.

**Deviations:** none.

**Open risks**
- LOW, owner cs-agentic-system-architect: the run only checks that the real corpus works, not that its verdict counts are correct. The corpus numbers (for example hub-backlog-1) were not compared to expected values.
- LOW, owner cs-agentic-system-architect: an item file without a verdict line is not retried against its sibling. For example, a `-verdict.md` with no `VERDICT:` line does not fall back to the `-report.md`. This follows the spec's "if it exists, else" wording.

**Awaiting a human order:** none. I ran no git write.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-821", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/friction_bench.py", "sha256": "bf11b69903e144332c5c1b79f9f5d6e6cee60795fb2718a92886474dac9f7526"}, {"path": "tests/test_friction_bench.py", "sha256": "a493be39e8034098509974e344e3457a5c8249a5ee07dbeae4cbb549162ecbdc"}], "checks_run": [{"command": "py planning/paradigm-convergence/checks/HUB-TLG-821.py", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "PASS"}, {"row": "A8", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "Real-corpus verdict counts not compared against expected values", "severity": "LOW", "owner": "cs-agentic-system-architect"}, {"risk": "No fallback from an item verdict file lacking a VERDICT line to its report file", "severity": "LOW", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```