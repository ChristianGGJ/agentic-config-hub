# godot-game-team

Four-pillar agentic configuration ecosystem for a **professional Godot 4.5 (2D) game
development team** using **C# + GDScript**. Ten governed agents, eighteen atomic skills
(~23 deterministic tools), twelve gated workflows, fifteen context packs.

- **Plane:** product (`ecosystems/`). The hub root pillars are the development plane and are
  never touched by this ecosystem.
- **Mode:** GENERAL for the game project (greenfield: no target repository yet) +
  CONTEXTUALIZED against the hub's own rules (script rules, quality gates, boundaries).
- **Self-contained:** no `../../` references from ecosystem components back into the hub.
  Anything needed was copied in.
- **Status:** see `MANIFEST.md` frontmatter (`draft` -> `gated` -> `delivered`).

## Pillar map

```
context/    15 packs   ground truth: engine facts, budgets, conventions, formats (read-only)
skills/     18 skills  atomic capabilities with deterministic Python tools (stdlib only)
agents/     10 agents  supervisor + 4 specialist pods + adversarial gate (all HARDENED >= 90)
workflows/  12 flows   gated orchestrations (hitl_gate_validator PASS, rules R1-R6)
```

Knowledge flows one way: `context/ -> skills/ -> agents/ -> workflows/`. Dependencies never
flow upstream, and no skill depends on another skill.

## Team topology

```
                       godot-tech-lead   (supervisor: PLAN + specs + MANIFEST + ledger)
                                |
   +-------------+--------------+--------------+--------------+
   | Pod CORE    | Pod RUNTIME  | Pod DATA     | Pod DELIVERY |
   | architecture| performance  | persistence  | qa           |
   | gameplay    | graphics     | tooling      | devops       |
   +-------------+--------------+--------------+--------------+
                                |
                       godot-code-auditor  (adversarial gate: audits, never produces)
                                |
                       human-reviewer      (HUMAN GATE + escalations)
```

## The six mastery areas this ecosystem encodes

| # | Area | Skills |
|---|------|--------|
| 1 | Software architecture and design patterns (IoC/DI, signal bus, FSM/BT, components) | `godot-decoupled-architecture`, `godot-state-machines`, `godot-component-architecture`, `godot-csharp-gdscript-interop` |
| 2 | Memory management and performance (pooling, profiler, threading) | `godot-object-pooling`, `godot-profiling-frame-budget`, `godot-threading-async` |
| 3 | Advanced rendering and asset pipeline (2D shaders, batching, viewports) | `godot-shader-2d`, `godot-batching-texture-pipeline`, `godot-viewport-postfx` |
| 4 | Persistence, save system and security (serialization, atomic saves, AES) | `godot-save-serialization`, `godot-atomic-save-crypto` |
| 5 | Native editor tooling (`@tool`, plugins, gizmos) | `godot-editor-tooling` |
| 6 | CI/CD, testing and build pipeline (GUT, Git LFS, GitHub Actions) | `godot-gut-testing`, `godot-git-lfs-assets`, `godot-ci-export-pipeline` |
| + | Planning and spec authoring (idea -> plan -> executable specs) | `game-feature-planning`, `game-spec-authoring` |

## Quality gates

Run these **from the hub root** (the development plane), never from inside this folder - which is why no
path below climbs out of the ecosystem:

```bash
# Agents: every agent file must score >= 90 (HARDENED)
python skills/agentic-system-architect/scripts/loop_auditor.py \
    ecosystems/godot-game-team/agents/<agent>.md --min-score 90

# Workflows: every workflow must PASS (rules R1-R6, zero CRITICAL/HIGH)
python skills/agentic-system-architect/scripts/hitl_gate_validator.py \
    ecosystems/godot-game-team/workflows/<workflow>.md
```

And these **from inside this folder**, using only the ecosystem's own tools:

```bash
# Skills: stdlib-only, argparse --help, --json flag, ASCII output, no network/LLM calls
python -m py_compile skills/*/scripts/*.py
python skills/godot-decoupled-architecture/scripts/coupling_scanner.py skills/
```

> The ecosystem is self-contained: **no component references the hub**, at runtime or on disk. The two
> hub commands above are the hub auditing this product folder, expressed as hub-relative paths.

## How to use this ecosystem

1. Read `context/` first - it is ground truth and read-only for agents.
2. Bring an idea to `godot-tech-lead` through `workflows/idea-to-spec-pipeline.md`. It produces
   `PLAN.md` plus one spec per work item under `specs/`.
3. Each spec is executed by the owning pod through the matching workflow
   (`new-gameplay-feature`, `shader-vfx-feature`, `save-system-change`, ...).
4. `godot-code-auditor` audits every artifact; `human-reviewer` holds every HUMAN GATE.
5. Nothing irreversible (save migration, LFS history rewrite, release publish) happens without
   an explicit per-action human order.

## Files

| Path | Purpose |
|------|---------|
| `MANIFEST.md` | Approved component inventory (H1) + Shared Iteration Ledger + wave plan |
| `HANDOFF.md` | Delivery report (Wave 5): scores, validator results, open risks |
| `context/` | 15 read-only ground-truth packs |
| `skills/` | 18 atomic skill packages |
| `agents/` | 10 agent configurations |
| `workflows/` | 12 gated workflow definitions |
