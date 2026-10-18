# HUB-TLG-111 - the gate fails closed, the linter refuses a missing target, a neutral marker (SEC102-06, -07, -09, -10)

| Field | Value |
|---|---|
| Work item | `HUB-TLG-111` |
| Engagement / wave | `hub-tooling-fixes` / cycle 2 (gate 3, decision D-3) |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at gate 3 on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `scripts/validate_repo.py`, `scripts/script_contract_linter.py`: gate tools (context/agent-lanes.md section 3), named by row HUB-TLG-111 of `planning/hub-tooling-fixes/manifest.md` section 17, approved at gate 3 on 2026-10-18 (D-3) |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 70 tool calls (55 child + 15 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `scripts/validate_repo.py`, `scripts/script_contract_linter.py`, `skills/rag-architect/scripts/retrieval_evaluator.py`, `tests/test_validate_repo_gates.py`, `tests/test_script_contract_linter.py`.
**Written by someone else:** `planning/hub-tooling-fixes/**` - the orchestrator.
**Out of scope:** `tests/test_skill_cli_research_rag.py` and `tests/test_validate_repo_registration.py` (they must stay green unchanged), `CLAUDE.md`, every other file. If the fix needs another file, stop and report it in the envelope instead of writing it.

## 2. Content

Findings of HUB-SEC-102 (`planning/hub-tooling-fixes/audits/HUB-SEC-102-report.md`), each reproduced by the parent on 2026-10-18:

1. **SEC102-06, `validate_repo.py` fails open.** `check_script_contract()` returns PASS ("skipped") when the linter file is missing, ignores the linter's exit code, and passes a report with `files_checked: 0`. Required: each of the three fails the gate with a message that names the cause; a clean run (`errors: 0`, files checked > 0, exit 0 or 1 consistent with errors) still passes and warnings still never fail.
2. **SEC102-07, `validate_repo.py` crashes on a pathological file.** The in-process `compile()` lets `RecursionError` (and `MemoryError`) escape: a file `x = 1 + 1 + ...` (200000 terms) crashes the gate with no report. Required: catch them per file; the file fails the check and is named; the run goes on. Fix the module docstring, which still says "(py_compile)".
3. **SEC102-09, the documented gate command lints nothing on Windows shells.** Under cmd and PowerShell `skills/*/scripts/` reaches the linter unexpanded, and `collect_files` silently drops a target that is neither a folder nor a `.py` file: the command in `CLAUDE.md` exits 0 with 0 files checked. Required: a target that does not exist makes the linter exit 2 with a one-line error on stderr; a target containing a glob character (`*`, `?`, `[`) is expanded by the linter itself (stdlib `glob`) and refused with exit 2 only when it matches nothing. `validate_repo.py`, which expands the glob itself, keeps working unchanged.
4. **SEC102-10, a changed meaning.** HUB-TLG-106 replaced the neutral marker of "Good precision/recall" in `skills/rag-architect/scripts/retrieval_evaluator.py` with `[WARN]`, contrary to its spec ("same meaning"). Required: a neutral ASCII marker (for example `[GOOD]` or `[OK]`), never `[WARN]`; `tests/test_skill_cli_research_rag.py` stays green unchanged.
5. **Tests.** `tests/test_validate_repo_gates.py` gains tests for 1 and 2 (it keeps reading `HUB_VALIDATE_REPO`); `tests/test_script_contract_linter.py` gains tests for 3 (keep its `SCRIPTS_DIR` line unchanged so the parent's check can retarget it). The new tests fail against the cycle-1 copies under `planning/hub-tooling-fixes/baseline/HUB-TLG-111/`. Existing tests stay green and are not weakened. Script contract C1-C8 holds for every scope file.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | the script-contract gate fails when the linter is missing, exits non-zero, or checks 0 files; a clean run passes | `planning/hub-tooling-fixes/checks/HUB-TLG-111.py` part A |
| A2 | a RecursionError file fails the syntax check and is named, no crash; the docstring no longer says py_compile | same script, part B |
| A3 | the linter exits 2 on a missing target; a literal `skills/*/scripts/` is expanded or refused, never dropped | same script, part C |
| A4 | no `[WARN] ... Good` marker in retrieval_evaluator.py; its regression test passes; it lints clean | same script, part D |
| A5 | both test files are green, gained tests, and fail against the cycle-1 copies; the registration tests stay green | same script, part E |
| A6 | 0 script-contract errors on the three scripts; parts A-C fail against the cycle-1 copies | same script, part F |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-tooling-fixes/checks/HUB-TLG-111.py
```

## 4. Rollback

Every scope file is tracked or recorded: cycle-1 copies under `planning/hub-tooling-fixes/baseline/HUB-TLG-111/`. Rollback is copying them back (or the owner's `git restore` for tracked files). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | Exit 2 on a missing target breaks a caller that passed optional folders | LOW | cs-agent-security-auditor (HUB-SEC-103 checks `validate_repo.py` passes only existing folders) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
