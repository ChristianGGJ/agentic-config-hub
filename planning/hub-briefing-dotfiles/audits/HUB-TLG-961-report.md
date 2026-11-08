H1 and H2 are written, but the acceptance command exits 1, so `success_predicate` has not fired. Acceptance is 27 of 28: A12 fails because one test outside my scope fails in the whole-suite run.

**The failing test.** `tests/test_validate_repo_registration.py::test_real_tree_has_no_drift` fails for `cs-agent-security-auditor`, `cs-agentic-system-architect` and `cs-tooling-engineer`. The error output is the Antigravity compiler's `W-RESIDUAL` and model-tier warnings from `agent_compiler`. I could not tell from that output why they fail the test. I didn't investigate or change anything there, since it is outside my grant. I also did not run a baseline without my change, because stashing is a git write. My two files don't touch the compiler or `validate_repo.py`, so I think the failure was already there. That is an inference, not something I checked.

**Changes**
- `skills/subagent-briefing/scripts/briefing_lib.py`: only `is_path_token` changed. It now also accepts a root dotfile, using the exact regex clause from the spec. The docstring says a root dotfile such as `.gitignore` is a path, and the existing sentences are kept.
- `tests/test_subagent_briefing.py`: three new methods, no existing method or helper touched.
  - `test_dotfile_tokens_are_paths`
  - `test_dotfile_lane_grant_uses_path_in_lane`
  - `test_dotfile_grant_end_to_end`
- The end-to-end test builds a temporary lanes copy with a `.gitignore` bullet under `cs-tooling-engineer`. It names `.gitignore` on the spec's `Gated files` row. `cs-tooling-engineer` is granted it in phase 4; `cs-agent-designer` is refused. No fixture file was added.

**Checks**

| Check | Exit | Pass code |
|---|---|---|
| `py -B -m unittest discover -s tests` | 1 | 0 |
| `script_contract_linter.py ... --strict` | 0 | 0 |
| `accept.py tlg961` | 1 | 0 |

- **Suite:** 837 tests ran, up from 834, with 1 failure (the one above).
- **Linter:** 5 files, 0 errors, 0 warnings.
- **Acceptance:** A1 to A11, A13, A14 and A15 pass. A12 is the only failure.

No git writes and no deviations.

```json
{"envelope_version": "1.0", "work_item": "HUB-TLG-961", "producer": "cs-tooling-engineer", "recipient": "cs-agentic-system-architect", "phase_reached": 4, "exit_condition_fired": "escalation_trigger", "files_written": [{"path": "skills/subagent-briefing/scripts/briefing_lib.py", "sha256": "b763405c6de0ef964e437c21c9c360f2c576661e771da8ae39525fde3300410b"}, {"path": "tests/test_subagent_briefing.py", "sha256": "ab8a6ddfb14b3f345a3921610040e0ca7d39f3f7faca20b98a9e6a0205863002"}], "checks_run": [{"command": "py -B -m unittest discover -s tests", "exit_code": 1, "expected_exit_code": 0}, {"command": "py -B scripts/script_contract_linter.py skills/subagent-briefing/scripts tests/test_subagent_briefing.py --strict", "exit_code": 0, "expected_exit_code": 0}, {"command": "py -B planning/hub-briefing-dotfiles/checks/accept.py tlg961", "exit_code": 1, "expected_exit_code": 0}], "dod_rows": [{"row": "A1", "result": "FAIL", "reason": "accept.py exits 1: only its A12 check fails, because the whole-suite run has 1 failure in test_validate_repo_registration.py (outside scope)"}, {"row": "A2", "result": "PASS", "reason": "accept.py A15: only the two scope files were touched"}, {"row": "A3", "result": "NOT_APPLICABLE", "reason": "the parent validates the envelope"}], "deviations": [], "open_risks": [{"risk": "test_validate_repo_registration.py::test_real_tree_has_no_drift fails on antigravity compile warnings for 3 agents; it appears to predate this change but I did not measure a baseline", "severity": "MEDIUM", "owner": "cs-agentic-system-architect"}], "awaiting_human_order": []}
```