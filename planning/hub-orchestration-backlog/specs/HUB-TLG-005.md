# HUB-TLG-005 - SKILL.md: how specs name SB13 targets (N1), and the subtree forms (N6)

| Field | Value |
|---|---|
| Work item | `HUB-TLG-005` |
| Engagement / wave | `hub-orchestration-backlog` / closing |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the closing approval of 2026-10-17 (decisions 2A and 3) |
| Phase authorized | 4 (implementation) |
| Gated files | none |
| Depends on | HUB-SEC-011 findings N1 and N6 (`planning/hub-orchestration-backlog/audits/HUB-SEC-011-verdict.md`) |
| Ledger state at issue | `assigned`, cycles 0/3, score `-` |
| Budget | 25 tool calls (20 child turns headless + 5 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `skills/subagent-briefing/SKILL.md`.
**Written by someone else:** none.
**Out of scope:** every other file; no code change.

## 2. Content

Two documentation changes, English and ASCII, nothing else in the file changes:

1. **N1, the owner's decision 2A.** Where SKILL.md explains that SB13 scans the spec and the parent's
   remarks (decision D-17), add: a spec or a remark that must name a command SB13 detects describes it
   in words, without writing the command itself (for example "the API call of the GitHub CLI with the
   POST method"), because a literal command in a spec makes its own briefing fail `--strict`. Note that
   this is a deliberate consequence of D-17, not a defect.
2. **N6.** The SB13 row also lists the subtree pull and the subtree merge forms of the git command,
   which the auditor already detects since HUB-TLG-004, next to the subtree push and add forms.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | The N1 rule is documented | the acceptance script finds `describes it in words` and `D-17` in SKILL.md |
| A2 | The SB13 row names the four subtree forms | the acceptance script finds `pull` and `merge` on the SB13 row |
| A3 | SKILL.md stays ASCII | the acceptance script counts zero non-ASCII bytes |
| A4 | The skill's tests still pass | `py -m unittest tests.test_subagent_briefing` exits 0 |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-orchestration-backlog/checks/HUB-TLG-005.py
```

## 4. Rollback

`.rollback/hub-orchestration-backlog-pre-2026-10-16.tar.gz` holds SKILL.md before the engagement; the
HUB-TLG-004 version is saved by the parent at `.rollback/HUB-TLG-005-SKILL.md.bak` before the dispatch.

## 5. Risks

| id | Risk | Severity (CRITICAL / HIGH / MEDIUM / LOW) | Owner |
|---|---|---|---|
| R1 | The registered copies drift after the change | LOW | cs-agentic-system-architect (HUB-ARC-006 recompile, declared up front) |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-17 | Issued |
