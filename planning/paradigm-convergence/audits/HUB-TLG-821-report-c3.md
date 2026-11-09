HUB-TLG-821 cycle 3 (spec r3), Phase 4. The acceptance command `py planning/paradigm-convergence/checks/HUB-TLG-821.py` exits 0 and prints A1-A10 all PASS. The script contract linter (--strict) reports zero findings on both files.

Summary of the change to scripts/friction_bench.py:
- Verdict lines are read plain, bold, backtick and quoted. Leading spaces and `*`, backtick and `>` are stripped, then the line must start with `VERDICT:`. The first token is cleaned of surrounding `*`, backticks and trailing punctuation. `PASS_WITH_RISKS` is not read as `PASS`.
- Each verdict item and cycle reads `-verdict.md` first. If that file is absent or has no verdict line, it falls back to `-report.md`.
- New metrics `verdicts_unclassified` and `items_without_verdict` are numbers when the engagement has at least one verdict item, and `n/a` otherwise.
- `verdicts` is `n/a` only when no item has any verdict line.
- Four kinds of partial input are listed under `skipped` with path and reason, and the run continues:
  - a run file with no result line;
  - a result line missing one of `num_turns`, `total_cost_usd` or `duration_ms` (the whole file is then left out of the sums, so the three metrics stay consistent);
  - a file with undecodable bytes (files are now read as strict UTF-8, no longer with `errors="replace"`);
  - an unreadable file or a broken JSON line (as before).
- A requested `--engagement` that does not exist exits 2 with a message naming it.
- I fixed a shadowing bug I introduced while editing: a loop variable named `number` hid the helper function `number`.

Changes to tests/test_friction_bench.py:
- I added one RED test per new rule: the four verdict forms, the report fallback, the unclassified and no-verdict counts, the skipped cases, and the missing-engagement exit.
- I extended the key list in the existing empty-engagement test with the two new metrics. No assertion was weakened, and every other test is unchanged.

Files written (sha256):
- scripts/friction_bench.py: 27b784c40d7eb921f112fd8774759bf181ce8bb7d3124ae77daeb46a3f44e031
- tests/test_friction_bench.py: e4bb3415209546fa67f0bf9fcd781df6809d27800a041a00af5da8ac8fa2ed2c

Checks run:
- `py -B planning/paradigm-convergence/checks/HUB-TLG-821.py`: exit 0 (pass is 0).
- That command covers the unittest module, the linter `--strict` on both files, and the full `unittest discover -s tests`. All three passed inside it.
- On the real `planning/` corpus the tool measured 15 engagements, with ASCII output and verdict counts equal to the check's independent recount on every one.

Acceptance: A1-A10 all PASS.

Deviations: none. The only files written in the repo are the two granted ones. I used one patch script in the scratchpad folder, outside the repo.

Open risks (LOW, owner cs-tooling-engineer):
- A result line missing a field drops the whole run file from the sums, so a partial file shows as `n/a` or as a smaller sum. This is listed under `skipped`.
- A file with undecodable bytes is excluded entirely instead of being read with replacement characters. The real corpus has none, so A6 matches.

Awaiting human order: none. No git write was run.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-821", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "scripts/friction_bench.py", "sha256": "27b784c40d7eb921f112fd8774759bf181ce8bb7d3124ae77daeb46a3f44e031"}, {"path": "tests/test_friction_bench.py", "sha256": "e4bb3415209546fa67f0bf9fcd781df6809d27800a041a00af5da8ac8fa2ed2c"}], "checks_run": [{"command": "py -B planning/paradigm-convergence/checks/HUB-TLG-821.py", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}, {"row": "A6", "result": "PASS"}, {"row": "A7", "result": "PASS"}, {"row": "A8", "result": "PASS"}, {"row": "A9", "result": "PASS"}, {"row": "A10", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "A result line missing one field excludes that whole run file from the sums (listed under skipped)", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "Files with undecodable bytes are excluded entirely rather than read with replacement characters; the real corpus has none", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```