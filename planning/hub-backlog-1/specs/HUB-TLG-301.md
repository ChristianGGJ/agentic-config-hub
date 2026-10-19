# HUB-TLG-301 - the agent compiler stops depending on line endings; link checks on the report, journal and sources (cycle 2)

| Field | Value |
|---|---|
| Work item | `HUB-TLG-301` |
| Engagement / wave | `hub-backlog-1` / cycle 2 (gate 2, decision D-2) |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the cycle approved at gate 2 on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `none` (`scripts/agent_compiler.py` is in the owner's lane; its outputs under `.claude/` and `.agents/` are never written by hand and are not in scope) |
| Depends on | `HUB-TLG-304 (serial: one writer at a time in the tree)` |
| Ledger state at issue | r2: `remediation`, cycle 2/3 (HUB-SEC-301 FAIL; gate 2, decision D-2) |
| Budget | 70 tool calls (55 child + 15 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `scripts/agent_compiler.py`, `tests/test_agent_compiler.py`.
**Written by someone else:** `planning/hub-backlog-1/**` - the orchestrator.
**Out of scope:** the hub's own `.claude/`, `.agents/` and `planning/hub-orchestration/compile-report.json`, `scripts/harness_parity_check.py` (HUB-TLG-304), `scripts/harness/**`, `tests/fixtures/**`, every other file. Never run the compiler against the hub root. If the fix needs another file, stop and report it in the envelope instead of writing it.

## 2. Content

Cycle 1 (r1) is delivered and its parts A-I pass. HUB-SEC-301 found five more defects in it; each is reproduced by the
parent's check (parts G, J, K, L, M, all failing today):

1. **SEC301-02 - normalise each side exactly once.** A source text file with `\r\r\n` line ends is normalised when
   copied and again when read back, so `--check` reports drift forever (part J). Required: normalisation is applied
   once to each side of every comparison and record (for example: compare and record over the normalised source and
   the normalised copy), so the result does not depend on how many times a file went through the compiler.
2. **SEC301-03 - file links.** A file link inside a source skill folder is dropped with no message (only directory
   links reach `W-SKILL-LINK`). Required: a file link is named in a `W-SKILL-LINK` warning and never copied (part K
   patches `os.path.islink` for one file, because this machine cannot create file symlinks; a unit test may do the same).
3. **SEC301-04 - a distinct code.** A source skill folder that is a link is refused with `E-SKILL-MISSING`, which the
   parity gate's P2 skips. Required: refuse it with a new, distinct code `E-SKILL-LINK` (part G).
4. **SEC301-05 - copy unchanged.** Text skill files are written with LF whatever the source uses. Required: every
   skill file is copied byte for byte (normalisation is for hashing and comparison only); state the binary rule (a
   NUL byte) and its limit in the module docstring (part L).
5. **SEC301-06 - the journal.** Journal entries are compared with the normalised hash only, so a journal written by
   the cycle-0 compiler (raw hashes) blocks the next compile after an interrupted run on a CRLF tree. Required: an
   entry matches when any migration form of the file (raw, normalised, CRLF of the normalised) appears in it (part M).
6. A hand edit against a raw-hash report is still refused (part N passes today and must keep passing). New tests cover
   1-5 and fail on the cycle-1 compiler (`planning/hub-backlog-1/baseline/c2/agent_compiler.py`). Existing tests stay
   green and are not weakened. Script contract C1-C8.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1-A9 | parts A-I of the check (cycle 1) keep passing; part F and G now assert the codes (`E-OUTPUT-FOREIGN`, `E-SKILL-LINK`) and that nothing is written | `planning/hub-backlog-1/checks/HUB-TLG-301.py` parts A-I |
| A10 | a `\r\r\n` source: the second compile writes nothing and `--check` is clean | part J |
| A11 | a file link inside a source skill is named in a warning and never copied | part K |
| A12 | a CRLF source skill file is copied byte for byte | part L |
| A13 | a journal with raw hashes from an interrupted cycle-0 run is accepted; `--check` then clean | part M |
| A14 | a hand edit against a raw-hash report is refused | part N |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-backlog-1/checks/HUB-TLG-301.py
```

## 4. Rollback

Both files are tracked; cycle-1 copies under `planning/hub-backlog-1/baseline/c2/`, cycle-0 under `planning/hub-backlog-1/baseline/`. Rollback is copying them back (or the owner's `git restore`). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | Copying unchanged reintroduces drift between the copy's bytes and its record | MEDIUM | parts A, B, D, J, L together; HUB-SEC-302 |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
| r2 | 2026-10-18 | Cycle 2 (D-2): SEC301-02 to -06; acceptance A10-A14; F and G assert their codes |
