# HUB-TLG-109 - the briefing auditor scans the parent's free text outside phase 4 (SEC101-01, -02, -04, -05)

| Field | Value |
|---|---|
| Work item | `HUB-TLG-109` |
| Engagement / wave | `hub-tooling-fixes` / `W2` (gate 2, decision D-2) |
| Single owner | `cs-tooling-engineer` |
| Issued by | `cs-agentic-system-architect`, from the manifest approved at gate 2 on `2026-10-18` |
| Phase authorized | `4` |
| Gated files | `skills/subagent-briefing/scripts/spawn_prompt_auditor.py`: gate tool (context/agent-lanes.md section 3), named by row HUB-TLG-109 of `planning/hub-tooling-fixes/manifest.md`, approved at gate 2 on 2026-10-18 (D-2) |
| Depends on | `none` |
| Ledger state at issue | r2: `remediation`, cycle 2/3 (HUB-SEC-102 PASS_WITH_RISKS on SEC102-03; gate 3, decision D-3) |
| Budget | 70 tool calls (55 child + 15 parent verification); `max_iterations` 3 |

## 1. Scope

**Files written by the owner:** `skills/subagent-briefing/scripts/spawn_prompt_auditor.py`, `tests/test_subagent_briefing.py`.
**Written by someone else:** `planning/hub-tooling-fixes/**` - the orchestrator.
**Out of scope:** `spawn_brief_builder.py`, `briefing_lib.py`, `handoff_envelope_validator.py`, the skill's `SKILL.md`, `references/` and `assets/`, every other file. If the fix needs another file, stop and report it in the envelope instead of writing it.

## 2. Content

Findings of HUB-SEC-101 on HUB-TLG-101 (manifest section 13; the verdict is `planning/hub-tooling-fixes/audits/HUB-SEC-101-report.md`).

1. **SEC101-01 (MEDIUM, confirmed by the parent).** Since HUB-TLG-101 a generated briefing takes its grants only from
   the builder's `Granted paths` section. Outside phase 4 a write instruction typed by the parent no longer fires:
   with the baseline builder and auditor, a phase-1 briefing whose `--remarks` or `--task` says
   "The producer will create: `scripts/new_tool.py` and write `tests/test_new_tool.py`." failed with SB11 and SB12;
   with the current pair it passes. Required: for a generated briefing in a phase other than 4, also scan the two
   regions the parent types freely - the `Parent remarks` section and the generated `**Task (generated from --task):**`
   line - for a write verb next to a path, as the hand-prompt scan does, and fire SB12 on a hit. Quoted spec text and
   attachments are still never scanned for grants (that was T1). **No false positive:** every briefing this engagement
   has dispatched (`planning/hub-tooling-fixes/audits/HUB-*-brief.md`, each with its spec and role) must still audit
   PASS. One of them says, in its remarks, "You write nothing. Compare each changed file with its baseline copy under
   `planning/...`": a negated verb, or a verb and a path in different sentences, is not a grant.
2. **SEC101-02.** "Generated" is decided by a `Briefing status` row anywhere outside the attachment. Required: only the
   section-1 table, before the first `## 1.` heading, decides it; a stray row elsewhere leaves a hand prompt a hand
   prompt (so its prose grant still fires SB12 through the fallback scan).
3. **SEC101-04.** Add a mutation test that keeps section 3's heading but removes the `Writes permitted` row and both
   no-write sentences, and expects SB4 from the older branch.
4. **SEC101-05.** `*` and numbered (`1.`) list items under the builder's `Granted paths` section are grants, like `-`.
5. **Cycle 2 (r2, decision D-3), from HUB-SEC-102.**
   - **SEC102-03.** A parent-typed write instruction outside phase 4 still passes when (a) the verb is inflected
     ("creates", "writes", "edited", "updating"), (b) the verb is off the list (add, delete, remove, rename, replace,
     patch, fix, save), or (c) a negation word appears anywhere in the sentence ("Write `scripts/x.py` with no other
     change."). Required: match verb stems and the wider list; a negation counts only when it governs the verb (right
     before it, as `NEGATED_BEFORE` does for git commands). The parent's check reproduces (a), (b) and (c); its
     level-2-heading case already fires and must keep firing. The no-false-positive guard (A2) still holds: every
     dispatched briefing of this engagement re-audits PASS.
   - **SEC102-05.** `+` bullets and `1)` numbering under the builder's `Granted paths` section are grants too.
   - **SEC102-12 (test hygiene).** Remove the no-op `replace` at `tests/test_subagent_briefing.py` line 305 (as of cycle 1),
     or make it do what its comment says.
6. Existing tests stay green and are not weakened; the r2 tests fail on the cycle-1 auditor
   (`planning/hub-tooling-fixes/baseline/HUB-TLG-109-c2/`). Script contract C1-C8.

## 3. Acceptance

| # | Criterion (machine-checkable) | Check |
|---|---|---|
| A1 | a phase-1 briefing with a prose grant in `--remarks`, and one with it in `--task`, each fire SB12; so do the four SEC102-03 wordings in `--remarks` | `planning/hub-tooling-fixes/checks/HUB-TLG-109.py` part A |
| A2 | every dispatched briefing of this engagement re-audits PASS, and HUB-TLG-101's acceptance still passes | same script, part B |
| A3 | a hand prompt with a stray `Briefing status` row and a prose grant fires SB12; a generated briefing stays clean | same script, part C |
| A4 | `*`, `1.`, `-`, `+` and `1)` items under the builder's section each fire SB12 in phase 5 | same script, part D |
| A5 | the suite is green, has more tests than the cycle-2 baseline, and fails against the cycle-1 auditor | same script, part E |
| A6 | the skill's scripts pass the script contract (`--strict`) | same script, part F |

**Acceptance command** (the parent re-runs this, never the child's own list):

```bash
py planning/hub-tooling-fixes/checks/HUB-TLG-109.py
```

## 4. Rollback

Both files are tracked and unchanged since HEAD b7f51ff; baseline copies under `planning/hub-tooling-fixes/baseline/HUB-TLG-109/`. Rollback is copying them back (or the owner's `git restore`). No commit by any agent.

## 5. Risks

| id | Risk | Severity | Owner |
|---|---|---|---|
| R1 | The remarks scan brings back false positives on legitimate remarks | MEDIUM | the parent's check (part B) and HUB-SEC-102 |
| R2 | The product copy in the godot ecosystem diverges until the sync item runs | LOW | cs-agentic-system-architect |

## 6. Revisions

| Rev | Date | Change |
|---|---|---|
| r1 | 2026-10-18 | Issued |
| r2 | 2026-10-18 | Cycle 2 (D-3): SEC102-03, SEC102-05, the no-op test line; A1, A4, A5 widened |
