# Spec Lifecycle Standard

How a work-item spec (`templates/work-item-spec.md`) lives and ends, so that a spec never becomes
the only place where something the project depends on is written down.

## States

| State | Entered when | Written by | What must be true |
|---|---|---|---|
| **open** | the orchestrator drafts the spec from an approved manifest row | orchestrator | section 0 quotes the owner verbatim; every field filled; the acceptance command is proven to FAIL before the change |
| **approved** | the manifest that lists the item passes its human gate | the owner approves; the orchestrator records it | the briefing generated from the spec passes `spawn_prompt_auditor.py --strict` |
| **done** | the item's acceptance command passes on the parent's re-run | orchestrator | section 7 (Closure) is filled: one row per S#, each pointing to where its durable knowledge now lives - a test, a validator rule, a `context/` row, an ADR - or `none` with a reason. It is filled here, before the wave's final verdict, so that verdict can read it (decision D-CLOSE-1) |
| **closed** | the wave's final verdict, which reads section 7, is recorded | orchestrator | the verdict found no finding open against section 7, or the owner accepted it at the gate |
| **exited** | the engagement's handoff is accepted | orchestrator | the spec is kept or removed according to the retention rule below |

A spec moves forward only. A requirement that changes after approval is a new dated quote in
section 0 and a revision row in section 6, never an edit of the old quote.

## Retention (decision D-5)

- **Hub:** an exited spec stays under `planning/<engagement>/specs/` as the engagement's record. The
  closure section is what makes it safe to stop reading it.
- **Product ecosystems:** an ecosystem may git-ignore and purge a spec only once it is **exited**, and
  only when every row of section 7 is closed: it points to a durable home (a test, a validator rule, a
  ground-truth row, a decision record), or it says `none` with a reason that states why the
  requirement needs no lasting home. A `none` row without such a reason blocks the purge. A purge
  deletes records that cannot be restored from git, so this check is never skipped.

## Why

A specification written in prose drifts away from the system it describes the moment the work is
done. The closure section turns each requirement into something that keeps being checked - a test, a
rule, a ground-truth row - so the spec can retire without taking knowledge with it.

## Checks

| Check | Tool |
|---|---|
| Section 0 quotes are on the owner's record | `skills/subagent-briefing/` owner-words check (W2, HUB-TLG-823; pending until that item closes) |
| The observation of a runnable artifact is recorded | the spec's `Observation` row and the ledger's observation column (`context/spawn-contract.md` section 7 step 4) |
| The briefing quotes section 0 byte for byte | `spawn_prompt_auditor.py --strict` (SB15) |
| Acceptance re-run by the parent | the spec's acceptance command (`context/spawn-contract.md` section 7) |
| Closure filled before the final verdict | the orchestrator at `done`; the auditor reads every section 7 in the wave's final verdict (D-CLOSE-1); the owner sees them in the handoff at the `exited` gate |

## Change Log

| Version | Date | Change | Author |
|---|---|---|---|
| 1.1.0 | 2026-11-08 | A `done` state: section 7 is filled when acceptance passes, before the wave's final verdict, which reads it; `closed` follows that verdict (HUB-SEC-822 SEC822-04; decision D-CLOSE-1; amendment A-W2-2, HUB-ARC-824). | ChristianGGJ |
| 1.0.1 | 2026-11-08 | Purge only at `exited`; a `none` row needs a reason that says why no lasting home is needed; observation check; TLG-823 marked pending (HUB-SEC-821 SEC821-05, 07, 08). | ChristianGGJ |
| 1.0.0 | 2026-11-08 | Initial standard (paradigm-convergence W2, HUB-ARC-822; blueprint IMP-13; decision D-5). | ChristianGGJ |
