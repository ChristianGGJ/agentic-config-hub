# HUB-TLG-305 - linter and test hygiene (SEC301-08 to -11, Q-5)

| Field | Value |
|---|---|
| Work item | `HUB-TLG-305` |
| Engagement / wave | `hub-backlog-1` / cycle 2 (gate 2, decisions D-2 and D-3) |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the cycle approved at gate 2 on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `scripts/script_contract_linter.py`, `skills/subagent-briefing/SKILL.md`: named by row HUB-TLG-305 of `planning/hub-backlog-1/manifest.md` section 10, approved at gate 2 on 2026-10-18 (D-2); `tests/test_contract_check.py` and `tests/test_engine_preflight.py` are untracked files of the engagement `harness-native-standards`, put in scope by D-3 (Q-5) and left uncommitted |
| Depends on | `HUB-TLG-301 c2` (serial) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (45 child + 15 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `scripts/script_contract_linter.py`, `tests/test_script_contract_linter.py`, `skills/subagent-briefing/SKILL.md`, `tests/test_approval_binding.py`, `tests/test_gate_conformance.py`, `tests/test_mcp_servers.py`, `tests/test_contract_check.py`, `tests/test_engine_preflight.py`.
**Written by someone else:** `planning/hub-backlog-1/**` - the orchestrator.
**Out of scope:** `scripts/validate_repo.py` (it must keep passing unchanged), the compiler and the parity check (HUB-TLG-301, -304), every other file. If the fix needs another file, stop and report it in the envelope instead of writing it.

## 2. Content

Findings of HUB-SEC-301 (`planning/hub-backlog-1/audits/HUB-SEC-301-report.md`) and the parent's measurement of Q-5:

1. **SEC301-08.** `--rule` is not checked against the known rule ids: `--rule c4` (wrong case) or `--rule C99` drops
   every finding and prints PASS. Required: an unknown rule id exits 2 with a one-line error naming it; known ids
   (C1-C8) behave as today.
2. **SEC301-09.** A target that yields no `.py` file is named only on stderr. Required: the `--json` result lists such
   targets under `empty_targets`, and `--strict-warnings` fails when one exists (a run without empty targets is
   unchanged).
3. **SEC301-10.** The SKILL.md sentence added by HUB-TLG-302 says SB4 fires when a generated briefing lacks the
   `### Granted paths` section; it also fires when the section appears more than once. Required: say both, and rewrap
   that paragraph like the rest of the file (no line over 115 characters).
4. **SEC301-11 and Q-5.** `-B` does not reach grandchildren (a test's subprocess that starts another Python process).
   Required: every Python subprocess started by the five test modules - the three of HUB-TLG-303 and
   `tests/test_contract_check.py`, `tests/test_engine_preflight.py` - runs with `PYTHONDONTWRITEBYTECODE=1` merged into
   the inherited environment (never replacing it). The last two recreate `scripts/__pycache__/schema_lite` today.
5. New tests in `tests/test_script_contract_linter.py` cover 1-2 and fail on the cycle-2 baseline linter (keep its
   `SCRIPTS_DIR` line unchanged). Existing tests stay green and are not weakened. Script contract C1-C8.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | an unknown `--rule` id exits 2; a known one runs | `planning/hub-backlog-1/checks/HUB-TLG-305.py` A1 |
| A2 | `empty_targets` in the `--json` result; `--strict-warnings` fails on an empty target alone | same script, A2 |
| A3 | SKILL.md names the missing and the duplicated case; that paragraph has no line over 115 characters | same script, A3 |
| A4 | the five test modules pass `PYTHONDONTWRITEBYTECODE`; the hardened HUB-TLG-303 acceptance (no new or rewritten cache after a plain full suite run) passes | same script, A4 |
| A5 | the linter suite is green, gained tests over the cycle-2 baseline, and fails against it | same script, A5 |
| A6 | script contract (`--strict`) on the linter and the six test files | same script, A6 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-backlog-1/checks/HUB-TLG-305.py
```

## 4. Rollback

Copies under `planning/hub-backlog-1/baseline/c2/` (tracked files also via the owner's `git restore`). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | An environment is replaced instead of extended and a test loses a variable it needs | LOW | the parent's check (each module passes) and HUB-SEC-302 |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
