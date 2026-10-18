# HUB-TLG-104 - C2 recognizes ArgumentParser subclasses; validate_repo lints every skill's scripts

| Field | Value |
|---|---|
| Work item | `HUB-TLG-104` |
| Engagement / wave | `hub-tooling-fixes` / `W1` |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at the gate on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `scripts/script_contract_linter.py`, `scripts/validate_repo.py`: gate tools (context/agent-lanes.md section 3), named by row HUB-TLG-104 and question Q-1 of `planning/hub-tooling-fixes/manifest.md`, approved 2026-10-18 (decision D-1) |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (45 child + 15 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `scripts/script_contract_linter.py`, `scripts/validate_repo.py`, `tests/test_script_contract_linter.py`.
**Written by someone else:** `planning/hub-tooling-fixes/**` - the orchestrator.
**Out of scope:** every skill's scripts (the 97 real findings of manifest section 8 are new work for gate 2, not this item: do not fix, exempt or touch them), `CLAUDE.md`, `tests/test_validate_repo_registration.py`, every other file. If the fix needs one of them, stop and report it in the envelope instead of writing it.

## 2. Content

Defect T4 (manifest section 2) and question Q-1 (decision D-1).

1. **C2 on subclasses.** Today C2 is satisfied only by a call whose dotted name ends in `ArgumentParser` (linter line ~365), so a tool that builds its parser as `class P(argparse.ArgumentParser)` and calls `P(...)` reads as "CLI entry point without argparse". All 14 C2 findings of the first Q-1 run (manifest section 8) are this case, including the hub's own gate tools `loop_auditor.py`, `hitl_gate_validator.py` and `react_trace_analyzer.py`. Required: a call to a class that derives from `argparse.ArgumentParser` - written `argparse.ArgumentParser` or imported with `from argparse import ArgumentParser`, directly or through another such class of the same module, defined at module level or inside a function - satisfies C2 exactly as a direct `ArgumentParser(...)` call does. Not satisfied: a class with no such base, and a subclass that is defined but never called. Resolution is within one module; no import of the scanned file, no execution.
2. **C3 on subclasses.** `add_argument("--json", ...)` on an instance of such a subclass already counts (C3 reads every `add_argument` call); keep it so.
3. **Q-1.** `check_script_contract()` in `validate_repo.py` lints `scripts/`, `mcp_servers/`, `tests/` and every `skills/*/scripts/` folder that exists, in one linter run, and its docstring says so. Nothing else changes in `validate_repo.py`: errors fail the gate, warnings do not. Once this lands the gate FAILS on the 97 real findings of manifest section 8: that is the expected outcome ("an unexamined green is worse than a red"), not a defect of this item.
4. Existing tests stay green and are not weakened. New tests in `tests/test_script_contract_linter.py` cover requirement 1 (each satisfied and each unsatisfied form) and fail on today's linter.
5. Script contract C1-C8 holds for both scripts.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | the four subclass forms satisfy C2 and the two negative forms still fire it | `planning/hub-tooling-fixes/checks/HUB-TLG-104.py` part A |
| A2 | 0 C2 findings over every `skills/*/scripts/` folder; the three agentic-system-architect gate tools lint with 0 errors | same script, part B |
| A3 | `validate_repo.py --json` reports, under `script_contract.results`, the same files_checked and errors as one direct linter run over `scripts`, `mcp_servers`, `tests` and every `skills/*/scripts` folder | same script, part C |
| A4 | the linter suite is green, has more tests than the baseline, and fails against the baseline linter | same script, part D |
| A5 | both scripts have 0 script-contract errors | same script, part E |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-tooling-fixes/checks/HUB-TLG-104.py
```

## 4. Rollback

The three files are tracked in git and unchanged since HEAD 655d2dc; the parent keeps a baseline copy under `planning/hub-tooling-fixes/baseline/HUB-TLG-104/`. Rollback is copying the baseline back (or the owner's `git restore` of the three paths). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The subclass rule is too broad and lets a tool without a real parser pass C2 | MEDIUM | cs-agent-security-auditor (HUB-SEC-101 checks the negative forms) |
| R2 | `validate_repo.py` turns red for the whole hub until gate 2 decides the 97 findings | MEDIUM | cs-agentic-system-architect (Q-3 at gate 2) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
