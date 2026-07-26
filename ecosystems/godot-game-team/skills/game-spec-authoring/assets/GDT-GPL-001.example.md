---
id: GDT-GPL-001
title: Implement the player controller states from the approved FSM spec
area: GPL
owner: godot-gameplay-agent
plan_task: GDT-GPL-001
milestone: M1
estimate_days: 3
state: approved
---

# GDT-GPL-001 - Player controller states

TEMPLATE / WORKED EXAMPLE: this file passes `spec_validator.py` with zero findings.
Copy `spec-template.md` for new work items; read this one to see what "executable"
looks like in practice.

## Goal

The player moves, jumps, attacks, takes damage, and dies according to the state graph
already approved in `specs/fsm/player.json`. When this ships, a designer can play the
room end to end with a keyboard or a gamepad, and no illegal state combination is
reachable (no attacking while dead, no jumping while stunned).

## Context to read (Phase 1, read-only)

- context/godot-engine-facts.md
- context/project-structure-conventions.md
- context/language-split-policy.md
- context/signal-bus-contract.md
- context/performance-budgets.md

## Scope

**In:** the six states declared in the approved spec (Idle, Walk, Jump, Attack, Hurt,
Dead), their transitions and guards, the machine that owns them, and the wiring in
`player_actor.tscn`. Input reading for keyboard and one gamepad layout.

**Out:** dash and double jump (GDT-GPL-004), enemy AI (GDT-GPL-003), the hit-flash
visual (GDT-GFX-001), save integration (GDT-SAV-001), audio, and any change to the
approved FSM spec itself - a needed change returns to the architect, it is not made here.

## Acceptance criteria (machine-checkable)

1. `fsm_spec_validator.py specs/fsm/player.json` reports PASS and every state id in the
   spec has exactly one script named after it.
2. `coupling_scanner.py scripts/gd/states/player scripts/gd/actors` reports zero BLOCKING
   findings.
3. `component_contract_linter.py scripts/gd/components` reports zero BLOCKING findings.
4. GUT test `test_player_states.gd` passes and drives every declared transition at least
   once.
5. Zero mode booleans remain in the player scripts: `grep -rn "is_attacking\|can_move" scripts/gd` returns nothing.
6. 60 s T1 capture with the room at maximum enemy count: script budget <= 4.0 ms at p99
   and zero stutters.
7. MANUAL: a designer plays the room end to end with a gamepad and reports no stuck state.

## Affected paths

- create: scripts/gd/states/player/idle.gd
- create: scripts/gd/states/player/walk.gd
- create: scripts/gd/states/player/jump.gd
- create: scripts/gd/states/player/attack.gd
- create: scripts/gd/states/player/hurt.gd
- create: scripts/gd/states/player/dead.gd
- create: tests/integration/test_player_states.gd
- modify: scenes/actors/player_actor.tscn
- modify: scripts/gd/actors/player_actor.gd

Anything not listed here is out of scope; discovering a needed extra file returns this
item to MANIFEST (Phase 2), it is not added silently.

## Verification commands

```bash
python skills/godot-state-machines/scripts/fsm_spec_validator.py specs/fsm/player.json
python skills/godot-decoupled-architecture/scripts/coupling_scanner.py scripts/gd/states/player scripts/gd/actors
godot --headless -s res://addons/gut/gut_cmdln.gd -gtest=res://tests/integration/test_player_states.gd -gexit
```

## Exit conditions

- `max_iterations`: 3 self-review-and-fix cycles, then escalate.
- `no_progress`: 2 consecutive cycles with the same failing checks -> stop and report.
- `oscillation`: the same two-fix A-B-A-B pattern within a window of 4 -> stop.
- `budget`: 40 tool calls / 15 minutes wall-clock for this item.
- `success_predicate`: every acceptance criterion above passes.
- `escalation_trigger`: ambiguity, a needed change to the approved FSM spec, or the cap
  above -> escalate to godot-tech-lead (human-reviewer for gate decisions).

## Risks and rollback

**Risk:** movement feel is subjective; the numbers in `CharacterStats` may need a second
tuning pass after playtest. Mitigation: values live in the resource, not in code, so
tuning is a data change.

**Risk:** the attack window and the animation may desynchronize. Mitigation: the window is
driven by animation track calls, not by a timer in code.

**Rollback:** delete the seven created files and `git checkout` the two modified ones. No
data migration is involved, so rollback is complete and immediate.

## Handoff

Report per the agent output contract: manifest diff (deviations must be empty), the result
of every acceptance criterion, the capture file path, the exit condition reached, and open
risks. Hand off to `godot-qa-agent` if additional coverage is warranted, and to
`godot-code-auditor` for the adversarial audit.
