# HUB-TLG-304 - the parity check uses the compiler's line-ending rule (SEC301-01)

| Field | Value |
|---|---|
| Work item | `HUB-TLG-304` |
| Engagement / wave | `hub-backlog-1` / cycle 2 (gate 2, decision D-2) |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the cycle approved at gate 2 on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `none` (`scripts/harness_parity_check.py` and its test are untracked files of the engagement `harness-native-standards`; owner decision D-2 / Q-4 puts them in scope here and leaves them uncommitted) |
| Depends on | `none` |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 60 tool calls (45 child + 15 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `scripts/harness_parity_check.py`, `tests/test_harness_parity_check.py`.
**Written by someone else:** `planning/hub-backlog-1/**` - the orchestrator.
**Out of scope:** `scripts/agent_compiler.py` (HUB-TLG-301 c2), `tests/fixtures/**`, every other file. Never run anything that writes the hub's registration. If the fix needs another file, stop and report it in the envelope instead of writing it.

## 2. Content

**SEC301-01 (HIGH, confirmed by the parent).** Since HUB-TLG-301 the agent compiler records the sha256 of a text skill
file with CRLF read as LF, and the sha256 of a binary file (one that contains a NUL byte) over its raw bytes. Rule P7
of `scripts/harness_parity_check.py` still hashes the raw bytes on disk (around line 1063) and compares them with the
record (around line 1108). Reproduced 2026-10-18: on the hub, after the recompile, P7 reports 768 failures; on a
fixture compiled with LF whose registered copies are then rewritten to CRLF, 8 failures.

Required:
1. P7 hashes a registered file with the compiler's rule: line endings normalised (CRLF -> LF, applied once) unless
   the file contains a NUL byte, raw bytes otherwise.
2. P7 accepts a registered file whose recorded hash matches any of the compiler's migration forms (the raw bytes,
   the normalised bytes, or the CRLF form of the normalised bytes), exactly as `skill_overwrite_problem` in
   `scripts/agent_compiler.py` does after HUB-TLG-301; a real content edit still fails P7.
3. Every Python subprocess `tests/test_harness_parity_check.py` starts runs with `-B` or `PYTHONDONTWRITEBYTECODE=1`
   (it leaves `scripts/__pycache__/schema_lite` in the tree today; SEC103-09).
4. New tests cover 1-3, including a registered copy rewritten to CRLF, and fail on today's parity check (keep the
   test file's `SCRIPTS_DIR` line unchanged so the parent's check can retarget it). Existing tests stay green and are
   not weakened. Script contract C1-C8.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | the hub's own registration: 0 P7 failures | `planning/hub-backlog-1/checks/HUB-TLG-304.py` A1 |
| A2 | fixtures: CRLF registered copies and a raw-hash report pass P7; a real content edit fails it | same script, A2 |
| A3 | the parity suite is green, gained tests, and fails against the cycle-2 baseline parity check | same script, A3 |
| A4 | script contract (`--strict`) on both files | same script, A4 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-backlog-1/checks/HUB-TLG-304.py
```

## 4. Rollback

Both files are untracked; copies under `planning/hub-backlog-1/baseline/c2/`. Rollback is copying them back. No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | P7 and the compiler drift apart again on a later change | MEDIUM | HUB-SEC-302 (a shared rule stated in both docstrings) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
