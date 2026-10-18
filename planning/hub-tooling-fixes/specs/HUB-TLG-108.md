# HUB-TLG-108 - validate_repo.py leaves no file behind and fails closed

| Field | Value |
|---|---|
| Work item | `HUB-TLG-108` |
| Engagement / wave | `hub-tooling-fixes` / `W2` (gate 2, decision D-2) |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at gate 2 on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `scripts/validate_repo.py`: gate tool (context/agent-lanes.md section 3), named by row HUB-TLG-108 of `planning/hub-tooling-fixes/manifest.md`, approved at gate 2 on 2026-10-18 (D-2) |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (45 child + 15 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `scripts/validate_repo.py`, `tests/test_validate_repo_gates.py` (new).
**Written by someone else:** `planning/hub-tooling-fixes/**` - the orchestrator.
**Out of scope:** `tests/test_validate_repo_registration.py`, `scripts/script_contract_linter.py`, every skill script (the Q-1 findings are HUB-TLG-105..107), every other file. If the fix needs another file, stop and report it in the envelope instead of writing it.

## 2. Content

Two defects found during W1 (manifest sections 11 and 13).

1. **A gate that leaves files behind.** `check_python_syntax()` runs `python -m py_compile <file>` for every script, and
   `py_compile` writes `__pycache__/*.pyc` next to each file whatever `-B` or `PYTHONDONTWRITEBYTECODE` say. Reproduced
   2026-10-18: one plain `validate_repo.py --json` run created 136 `.pyc` files across `scripts/`, `skills/`, `tests/`,
   `mcp_servers/` and `ecosystems/`. Required: the syntax check proves each file compiles without writing anything
   anywhere in the tree (for example `compile(source, path, "exec")` in-process, or `py_compile` with `cfile` in a
   temporary directory that is removed afterwards). A syntax error still fails the check and names the file; the set of
   files checked does not change.
2. **Fail-open.** `check_script_contract()` returns PASS when the linter's JSON lacks an `errors` key
   (`report.get("errors", 0) == 0`). Required: a missing or non-integer `errors` fails the gate with a message that says
   so; `errors: 0` passes, `errors > 0` fails, warnings never fail.
3. **The test file** `tests/test_validate_repo_gates.py` (stdlib `unittest`, runnable as `py -B tests/test_validate_repo_gates.py`)
   loads `validate_repo.py` from the path in the environment variable `HUB_VALIDATE_REPO`, defaulting to
   `<repository>/scripts/validate_repo.py`, and covers: a scratch tree with a good and a bad script (the bad one fails
   and is named, no `.pyc` is left in the scratch tree); the three `errors` cases of requirement 2 (by replacing
   `run_command`, as `tests/test_validate_repo_registration.py` does). It fails against the baseline copy.
4. Script contract C1-C8 holds for both files; `tests/test_validate_repo_registration.py` stays green.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | a plain `validate_repo.py --json` run leaves no created or changed path in the tree, and still covers every script | `planning/hub-tooling-fixes/checks/HUB-TLG-108.py` part A |
| A2 | in a scratch tree a syntax error fails the check and is named; a clean tree passes; no `.pyc` is left | same script, part B |
| A3 | `check_script_contract` fails without an `errors` key, passes on 0, fails on 2 | same script, part C |
| A4 | the new test file passes, reads `HUB_VALIDATE_REPO`, fails against the baseline; the registration tests stay green | same script, part D |
| A5 | 0 script-contract errors on both files | same script, part E |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-tooling-fixes/checks/HUB-TLG-108.py
```

## 4. Rollback

`scripts/validate_repo.py` is tracked and unchanged since HEAD b7f51ff; baseline copy under `planning/hub-tooling-fixes/baseline/HUB-TLG-108/`. Rollback is copying it back and deleting the new test file (or the owner's `git restore` / `git clean`). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The in-process compile accepts a file that `py_compile` would reject | LOW | cs-agent-security-auditor (HUB-SEC-102) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
