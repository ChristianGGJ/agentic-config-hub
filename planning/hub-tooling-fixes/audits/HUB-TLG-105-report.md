## Summary

HUB-TLG-105 is done. The six agenthub scripts now pass the script contract (C3 and C4), and the new regression test passes. The acceptance command `py -B planning/hub-tooling-fixes/checks/HUB-TLG-105.py` exits 0 with parts A to E all PASS.

- **C4 (ASCII):** I replaced the non-ASCII characters in all six scripts with ASCII equivalents:
  - em dash with `-`
  - box drawing with `-`, `|`, `+--` and `` `-- ``
  - check marks with `[OK]`, `[FAIL]` and `[WARN]`
  - `²` with `^2`
  - `→` with `->`
- **C3 (`--json`):** Every script has a `--json` flag.
  - **Alias:** On the tools that already had `--format json`, it is an alias for that format.
  - **Errors:** In JSON mode errors print `{"error": "..."}` to stdout with exit 1 (text mode still prints `Error: ...` to stderr).
  - **Demo:** `--demo --json` returns `{"demo": true, "output": [...]}`.
  - **`dry_run.py`:** `--json` prints one object with all six check sections and exits 0 or 1 depending on whether they all pass.
- **Test:** `tests/test_skill_cli_agenthub.py` has six cases covering `--help`, demos, `dry_run`, the init/session/board lifecycle and error paths. It reads `HUB_SKILLS_DIR`, runs everything as subprocesses in a temp directory, and never runs git.

## Files written

| Path | sha256 |
|---|---|
| `skills/agenthub/scripts/board_manager.py` | `968d54dcfa4bccfd67f06f003fb63c4d07a835c464898ae3dff8e6295739c9b1` |
| `skills/agenthub/scripts/dag_analyzer.py` | `aa199ec8cfca96dcec3ea4e765bf219a2b9686f7a442ca96f66bbb9e08884d3b` |
| `skills/agenthub/scripts/dry_run.py` | `0dbf73dc056801ccb17bae4e644fa28ccc5f2001c42935411cea2df5cb81c36c` |
| `skills/agenthub/scripts/hub_init.py` | `d8c94b3f9b17ad4edf2559d4fa646391ac9aebeb17daa6ace8306c092b812902` |
| `skills/agenthub/scripts/result_ranker.py` | `2580b65432ab6c6e119c7d297e709449f505e5aa91e66efa8f94a9a0c50dc173` |
| `skills/agenthub/scripts/session_manager.py` | `a50bb1baca1af21761e718f7abb9f0e4e29e2ff6720190d67dd003a2d9e15d31` |
| `tests/test_skill_cli_agenthub.py` | `39c94ff028be857e7cce9575d50d9bda79efa955044eb2f39aeeeba661062c12` |

## Checks run

| Command | Exit | Pass code |
|---|---|---|
| `py -B planning/hub-tooling-fixes/checks/HUB-TLG-105.py` | 0 | 0 |
| `py -B tests/test_skill_cli_agenthub.py` | 0 | 0 |
| `py -B scripts/script_contract_linter.py skills/agenthub/scripts tests/test_skill_cli_agenthub.py --strict` | 0 | 0 |

I did not run the full `unittest` suite, because sibling items are still changing other files. The linter reports 0 errors and 0 warnings on all seven files, so C7 and C8 are clean too.

## Acceptance

A1 to A5 are all PASS. The test fails against the baseline scripts with 6 failures and passes against a copy of the current ones.

## Deviations

None: every file written is a granted path.

## Open risks

- **Behavior change on `board_manager.py --post`:** With `--format json` (or `--json`), `--post` and `--thread` now print a JSON object instead of the text line "Posted to ...". I did this so `--json` matches `--format json`, but it changes existing `--format json` output for those two commands. Severity LOW; owner `cs-tooling-engineer`.
- **Empty-result JSON on three tools:** With `--format json`, the "no sessions", "no branches" and cleanup paths now print JSON instead of text. Severity LOW; owner `cs-tooling-engineer`.
- **Existing bug fixed in `dry_run.py`:** It crashed with `UnicodeDecodeError` under cp1252 because it read files with the locale encoding. It now reads them as UTF-8 with `errors="replace"`. This goes slightly beyond the spec's list, but the same file was in scope and `--json` could not work without it. Severity LOW; owner `cs-tooling-engineer`.
- **`dag_analyzer.py` with several modes:** With `--json`, combining `--frontier`, `--graph` and `--status` still prints several JSON values, as `--format json` always did. Severity LOW; owner `cs-tooling-engineer`.

## Awaiting a human order

None. I made no git writes.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-105", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "success_predicate", "files_written": [{"path": "skills/agenthub/scripts/board_manager.py", "sha256": "968d54dcfa4bccfd67f06f003fb63c4d07a835c464898ae3dff8e6295739c9b1"}, {"path": "skills/agenthub/scripts/dag_analyzer.py", "sha256": "aa199ec8cfca96dcec3ea4e765bf219a2b9686f7a442ca96f66bbb9e08884d3b"}, {"path": "skills/agenthub/scripts/dry_run.py", "sha256": "0dbf73dc056801ccb17bae4e644fa28ccc5f2001c42935411cea2df5cb81c36c"}, {"path": "skills/agenthub/scripts/hub_init.py", "sha256": "d8c94b3f9b17ad4edf2559d4fa646391ac9aebeb17daa6ace8306c092b812902"}, {"path": "skills/agenthub/scripts/result_ranker.py", "sha256": "2580b65432ab6c6e119c7d297e709449f505e5aa91e66efa8f94a9a0c50dc173"}, {"path": "skills/agenthub/scripts/session_manager.py", "sha256": "a50bb1baca1af21761e718f7abb9f0e4e29e2ff6720190d67dd003a2d9e15d31"}, {"path": "tests/test_skill_cli_agenthub.py", "sha256": "39c94ff028be857e7cce9575d50d9bda79efa955044eb2f39aeeeba661062c12"}], "checks_run": [{"command": "py -B planning/hub-tooling-fixes/checks/HUB-TLG-105.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B tests/test_skill_cli_agenthub.py", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py skills/agenthub/scripts tests/test_skill_cli_agenthub.py --strict", "exit_code": 0, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "PASS"}, {"row": "A2", "result": "PASS"}, {"row": "A3", "result": "PASS"}, {"row": "A4", "result": "PASS"}, {"row": "A5", "result": "PASS"}], "deviations": [], "open_risks": [{"risk": "board_manager --post/--thread with --format json now prints a JSON object instead of the text line", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "empty-result paths (no sessions, no branches, cleanup) print JSON under --format json instead of text", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "dry_run.py now reads files as UTF-8 with errors=replace to fix a pre-existing cp1252 crash, slightly beyond the listed changes", "severity": "LOW", "owner": "cs-tooling-engineer"}, {"risk": "dag_analyzer with several modes and --json still prints several JSON values, as --format json always did", "severity": "LOW", "owner": "cs-tooling-engineer"}], "awaiting_human_order": []}
```