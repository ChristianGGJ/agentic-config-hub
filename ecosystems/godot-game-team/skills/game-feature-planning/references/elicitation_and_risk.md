# Elicitation and Risk for Game Planning

How to ask a human the fewest questions that make a plan possible, when to stop asking, and how to
turn what nobody said into a risk register instead of a surprise.

---

## 1. The bounded question loop

```
coverage check -> batch of <= 5 questions -> update plan shape -> coverage check again
   repeat while the last batch changed the plan's shape
   hard cap: 3 batches
```

Rules:

1. **Never ask what the brief answers.** Run `scope_coverage_checker.py` first; ask only about what it
   reports missing.
2. **Batch, do not drip.** Five questions in one message respect the human's time; twenty single
   questions exhaust it and produce worse answers.
3. **Order by plan impact.** A question whose answer changes the milestone structure comes before one
   that changes a number.
4. **Saturation is the exit condition.** When a full batch changes nothing about the plan's shape,
   stop - more questions are extraction, not elicitation.
5. **Cap at 3 batches** (`max_iterations`). Hitting it means the idea is not ready: escalate with the
   specific unknowns rather than planning around a fog.
6. Every unanswered question becomes an **assumption** or a **risk**, written into the plan. Nothing
   is invented silently.

---

## 2. Question priority ladder

| Rank | Question class | Why first | Example |
|------|----------------|-----------|---------|
| 1 | Platform and target hardware | Decides renderer, budgets, export matrix, CI | "Windows only, or also Linux/web?" |
| 2 | Core loop and failure state | Decides which systems exist at all | "What happens when the player dies?" |
| 3 | Content volume | Decides pooling sizes, load strategy, art pipeline | "How many enemies on screen at the worst moment?" |
| 4 | Save model | Hardest to change later | "Slots, or one continuous save? Progress or run state?" |
| 5 | Input scope | Drives remapping and accessibility work | "Keyboard only, or gamepad too?" |
| 6 | Scope boundary | Prevents creep | "What is explicitly NOT in this milestone?" |
| 7 | Numbers and tuning | Cheap to change, so ask last | "How much damage does the basic attack do?" |

Class 7 questions are the ones teams ask first and should ask last: they are data, and data lives in a
`Resource` a designer edits without a plan change.

---

## 3. Question quality

| Weak question | Strong question | Difference |
|---------------|-----------------|------------|
| "Any performance requirements?" | "Should the slice hold 60 FPS on your old laptop at 1080p, or is 45 acceptable?" | Offers a decidable choice with the real trade-off |
| "How should saving work?" | "When the player dies, do they resume at a checkpoint in the room, or reload the last save slot?" | Names the two designs the answer picks between |
| "What platforms?" | "Windows only for the slice, with Linux later - or both from the start?" (CI cost: one extra job) | States the cost of each branch |
| "Is accessibility important?" | "Which do you want in the slice: full key rebinding, a screen-shake toggle, or both?" | Converts a value question into a scope decision |

A strong question contains the alternatives and their consequence. That is what lets a busy human answer
in three words.

---

## 4. Assumption records

An assumption is a decision the planner made because the human did not, written where it will be seen:

```markdown
## Assumptions (recorded, not invented)
1. One room, one enemy type for the slice. More enemy types are M2 work.
2. Keyboard plus one gamepad layout; full remapping ships with M1 as the accessibility baseline.
3. T1 (integrated GPU laptop, 1080p) is the performance target - it matches "my old laptop".
```

Rules: each assumption is falsifiable, attributed to the gap it fills, and cheap to overturn before work
starts. An assumption discovered wrong **after** implementation is a replan, which is why they are
listed at the gate rather than buried.

---

## 5. Declared exclusions

The most under-used planning tool. A domain the plan will not address is written down as excluded:

```markdown
## Out of scope for this plan (declared, not forgotten)
- Localization: English only; no string extraction pass yet.
- Online leaderboard and any account or cloud data handling.
- Monetization, store page, and age-rating submission.
```

This is what lets the coverage checker distinguish **forgotten** (a defect) from **decided** (a plan).
It also protects the team: a request for an excluded feature becomes a new plan rather than silent
scope growth.

---

## 6. Premortem: imagine the failure, then prevent it

Before the gate, ask: *"It is three months later and the slice failed. What happened?"* Then write the
answers down. Typical game-project answers and their mitigations:

| Premortem answer | Mitigation that goes into the plan |
|------------------|-----------------------------------|
| "It ran at 30 FPS on the target laptop" | A capture task in M1 with the budget as acceptance criteria |
| "Saves broke when we changed the room format" | Migration scaffold from `schema_version` 1, with a fixture test |
| "The editor tool corrupted a level" | UndoRedo mandatory, tool tested on copies, linter rule enforced |
| "Nobody could tell if a change broke combat" | GUT suite as an M1 item, not an M3 wish |
| "The build only worked on one machine" | CI export + launch check as an M1 acceptance criterion |
| "We kept rewriting the player" | The FSM spec is approved before implementation, not after |
| "Assets ballooned the repo" | LFS patterns as an M0 item with an auditor |

Each mitigation is an item or a criterion - never a good intention. A premortem answer without a plan
change was a conversation, not a mitigation.

---

## 7. The risk register

Every task carries a one-line `risk` field. The plan aggregates the serious ones:

| Field | Content |
|-------|---------|
| Risk | What could go wrong, in one sentence |
| Trigger | The observable sign it is happening |
| Impact | Which milestone or criterion it threatens |
| Mitigation | The item or criterion that reduces it |
| Owner | Who watches for the trigger |

Rules: a HIGH risk with no mitigation blocks the gate. A risk whose trigger nobody can observe is not a
risk, it is an anxiety - either make it observable or drop it.

---

## 8. Checklist before the plan gate

- [ ] Coverage checker run **before** questions; questions limited to real gaps.
- [ ] At most 3 batches of at most 5 questions; saturation or cap recorded.
- [ ] Every unanswered gap is an assumption or a declared exclusion, in writing.
- [ ] Premortem run; every answer produced a plan change.
- [ ] Every HIGH risk has a mitigation with an owner and an observable trigger.
- [ ] Nothing in the plan was invented without being marked as an assumption.
