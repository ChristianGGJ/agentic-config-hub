---
name: "godot-decoupled-architecture"
description: "Use when wiring nodes in a Godot 4 project without hardcoded paths: injecting dependencies with @export or a composition root, designing or extending the global signal bus (Observer), replacing get_node(\"/root/...\") and get_parent().get_parent() chains, deciding between a direct signal and a bus event, or auditing a scene tree for coupling defects with coupling_scanner.py."
---

# Decoupled Architecture for Godot 4 (IoC / DI + Signal Bus)

## Overview

Spaghetti in a Godot project has one dominant cause: **nodes fetching other nodes by path**. The
moment a script writes `$Body/Sprite2D/Trail` or `get_node("/root/World/Enemies/Boss")`, it has
married the whole scene tree. Renaming a node, reparenting a scene, or instantiating the actor in a
different context breaks it silently.

This skill owns **wiring**: how a node receives what it needs (inversion of control and dependency
injection in engine terms), and how systems notify each other without knowing each other (the
global signal bus / Observer pattern).

It does **not** own component decomposition (that is the component-architecture skill) or behavior
over time (state machines). It answers exactly two questions:

1. **How does this node get its dependency?** -> injection, never a path lookup.
2. **How does this system tell the others something happened?** -> a signal, and a bus event only
   when the listeners are genuinely unknown to the emitter.

## When to use

- A new node needs a reference to another node, a service, or data.
- A system must react to something that happens far away in the tree (player died, item picked up).
- A review or audit found `get_node("/root/...")`, `get_parent().get_parent()`, or deep `$A/B/C`
  paths.
- A new global event is proposed - the bus contract must be extended before the code uses it.
- A scene cannot be instantiated in isolation for a test, because it reaches outside itself.

## The four wiring mechanisms (in priority order)

| # | Mechanism | Use when | Cost |
|---|-----------|----------|------|
| 1 | **`@export` reference** assigned in the editor or by the parent | The dependency is a sibling, a child, or a scene-level collaborator | Zero runtime lookup; visible in the inspector |
| 2 | **Constructor-style injection from a composition root** (a factory/spawner sets properties right after `instantiate()`) | The dependency is only known at spawn time | One assignment per spawn |
| 3 | **Declared autoload service** called by its global name | The dependency is a genuine process-wide service (save, pools, routing, settings) | Global, so it must stay a service, not gameplay state |
| 4 | **Signal / bus event** | The emitter must not know who listens | One connection per listener |

Rule of thumb: **1 and 2 for "I need this thing", 4 for "this happened", 3 only for services listed
in `context/project-structure-conventions.md`.**

Anything not on this list - especially a path lookup outside the node's own subtree - is a coupling
defect.

## Workflow 1: wire a new node without paths

**Goal:** a node that can be instantiated anywhere, including in a test.

1. **Phase 1 (read-only)** - read `context/project-structure-conventions.md` (placement, autoload
   registry) and `context/boundaries-and-forbidden-calls.md` (the forbidden coupling table).
2. List what the node needs: nodes, data resources, services.
3. For each need, pick the mechanism from the table above. Default to `@export`.
4. Declare the dependency and fail loudly when it is missing:

   ```gdscript
   @export var health: Node
   @export var stats: CharacterStats

   func _get_configuration_warnings() -> PackedStringArray:
       var warnings: PackedStringArray = []
       if health == null:
           warnings.append("health is required: assign a HealthComponent.")
       if stats == null:
           warnings.append("stats is required: assign a CharacterStats resource.")
       return warnings
   ```

5. Resolve nothing in `_process`. Cache in `_ready()` if a lookup is unavoidable, and record why in
   the change manifest.
6. **Verify:**

   ```bash
   python scripts/coupling_scanner.py scripts/ scenes/ --autoloads EventBus,SaveService,PoolService,SceneRouter,GameSettings
   ```

   Expected: zero BLOCKING findings (exit 0).

## Workflow 2: decide direct signal vs bus event

**Goal:** notify without creating a new dependency, and without turning the bus into a god object.

1. Answer: **does the emitter already have a legitimate reference to the listener** (parent-child,
   or an injected collaborator)?
   - Yes -> a **direct signal** on the emitter. Do not touch the bus.
2. Answer: **are the listeners unknown, plural, or far away** (HUD, audio, achievements, analytics)?
   - Yes -> a **bus event**.
3. Answer: **does the emitter need a result back**?
   - Yes -> neither. That is a call on an injected reference; the bus is one-way.
4. Before writing code, add the event to `context/signal-bus-contract.md` (name in past tense,
   payload <= 4 fields, data not live node references) and get it approved. Using an undeclared
   event is a contract violation.
5. Connect in `_ready()`, disconnect in `_exit_tree()` when the listener can outlive the emitter.
6. **Verify:** the emitter file contains no reference to any listener type; the scanner reports no
   new findings.

## Workflow 3: audit and refactor an existing coupling defect

**Goal:** remove a path dependency without changing behavior.

1. Scan and triage:

   ```bash
   python scripts/coupling_scanner.py scripts/ --json > coupling.json
   ```

2. Group findings by rule (C1-C9). The rule table in `references/injection_patterns.md` maps each
   rule to its refactor.
3. For each BLOCKING finding, write the refactor in the change manifest **before** touching code:
   which reference becomes an `@export`, which parent does the wiring, which event replaces the
   reach.
4. **HUMAN GATE** if the refactor spans more than one scene (bulk refactor is a COSTLY action -
   see the `refactor-decoupling-pass` workflow).
5. Refactor one node at a time; re-run the scanner after each.
6. **Verify:** scanner exit 0 on the touched paths, and the existing tests still pass.

## Rule reference (coupling_scanner.py)

| Rule | Finding | Default severity | Refactor |
|------|---------|------------------|----------|
| C1 | Absolute path to a non-autoload | BLOCKING | Inject with `@export`, or route through an event |
| C2 | Absolute path to a declared autoload | ADVISORY | Call the autoload by global name |
| C3 | Two or more levels up (`get_parent().get_parent()`) | BLOCKING | Parent passes the reference down |
| C4 | Sibling through the parent | BLOCKING | Parent wires both, or signals |
| C5 | Hardcoded path, 3+ segments | BLOCKING | `%UniqueName` or `@export` |
| C6 | Hardcoded path, 2 segments | ADVISORY | `%UniqueName` or `@export` |
| C7 | `find_child` / `find_children` | ADVISORY (BLOCKING in a hot path) | Resolve once in `_ready` |
| C8 | Group query inside a hot path | BLOCKING | Cache on change via a signal |
| C9 | `get_parent()` outside setup | ADVISORY | Depend on an injected reference |

Suppression exists but costs a reason on the line:
`get_node("/root/Debug")  # coupling-ok: debug overlay, editor builds only`. A suppression without a
reason does not suppress, and every suppression appears in the report so the auditor sees it.

## Tools

| Tool | Purpose |
|------|---------|
| `scripts/coupling_scanner.py` | Scan `.gd`/`.cs` for rules C1-C9; `--json` for CI, `--fail-on {blocking,any,never}`, `--extra-hot` for project-specific per-frame functions |

```bash
python scripts/coupling_scanner.py --help
python scripts/coupling_scanner.py scripts/gd/actors/ --fail-on any
python scripts/coupling_scanner.py scripts/ --json | python -m json.tool > /dev/null && echo "valid json"
```

## References

| File | Contents |
|------|----------|
| `references/injection_patterns.md` | The four mechanisms in depth, composition roots, service-locator boundaries, C# DI notes, rule-to-refactor table, testability consequences |
| `references/event_bus_design.md` | Observer pattern in Godot, bus rules and anti-patterns, event naming and payload design, connection lifecycle, debugging a bus |

## Assets

| File | Use |
|------|-----|
| `assets/event_bus.gd` | The `EventBus` autoload: signal declarations only, zero state, zero logic |
| `assets/EventBus.cs` | C# equivalent for projects whose bus lives on the C# side |
| `assets/composition_root.gd` | A spawner/factory that injects dependencies right after `instantiate()` |

## Anti-patterns this skill refuses to produce

- `get_node("/root/World/...")` anywhere outside a declared autoload access.
- A component that finds its collaborators by walking the tree.
- A bus event used as a request/response channel ("give me the player position").
- A bus that stores state ("`EventBus.last_damage`") or contains an `if`.
- An autoload added to solve a wiring problem that `@export` already solves.
- A node whose test requires building half the game's scene tree to run.

## Success criteria

1. `coupling_scanner.py` reports **zero BLOCKING** findings over the touched paths.
2. Every dependency is visible: either an `@export` in the inspector, an injected assignment in a
   composition root, or a declared autoload from the registry.
3. Every new global event exists in `context/signal-bus-contract.md` **before** any code uses it.
4. Each touched scene can be instantiated standalone in a GUT test without errors.
