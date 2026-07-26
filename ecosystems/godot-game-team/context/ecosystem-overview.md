---
name: "ecosystem-overview-context"
version: "1.0.0"
description: "Ground truth about the godot-game-team ecosystem: topology, pods, roles, artifacts, and gate map."
type: "context"
---

> READ-ONLY GROUND TRUTH. Agents load this pack in Phase 1 (DISCOVERY); nothing writes to it
> during a run. It states what the ecosystem IS, never what an agent should do.

## Identity

- **Ecosystem:** `godot-game-team`
- **Purpose:** a professional game development team, expressed as agentic configuration, for a
  **Godot 4.5** project written in **C# + GDScript**, targeting **2D**.
- **Plane:** product. It lives under `ecosystems/godot-game-team/` and is self-contained.
- **Stage:** greenfield - the game repository does not exist yet. Context packs hold canonical
  engine facts plus the conventions this team adopts.

## The four pillars in this ecosystem

| Pillar | Count | Role |
|--------|-------|------|
| `context/` | 15 packs | Ground truth. Read-only for every agent, in every phase. |
| `skills/` | 18 atomic skills | Capabilities with deterministic Python tools. Zero cross-skill dependencies. |
| `agents/` | 10 agents | Roles that orchestrate skills under loop controls and HITL gates. |
| `workflows/` | 12 workflows | Ordered multi-agent orchestrations with approval gates. |

Knowledge flows one way: `context/ -> skills/ -> agents/ -> workflows/`.

## Team topology (supervisor + 4 pods + adversarial gate)

| Role | Agent | Pod | Owns |
|------|-------|-----|------|
| Team Lead (Supervisor) | `godot-tech-lead` | - | PLAN, specs, Change Manifest, Shared Iteration Ledger (only writer), integration audit |
| Patterns authority | `godot-architecture-agent` | CORE | DI/IoC decisions, signal bus contract proposals, FSM/BT design, component decomposition, C#/GDScript split |
| Systems implementer | `godot-gameplay-agent` | CORE | Character controllers, combat, inventory, AI behaviors on top of approved patterns |
| Performance owner | `godot-performance-agent` | RUNTIME | Profiling, frame-budget defense, object pooling, threading offload |
| Technical artist | `godot-graphics-agent` | RUNTIME | 2D shaders, batching and atlases, viewports and post-processing, import settings |
| Persistence owner | `godot-persistence-agent` | DATA | Save schema, migrations, atomic writes, encryption |
| Tools engineer | `godot-tooling-agent` | DATA | `@tool` scripts, editor plugins, gizmos, custom inspectors |
| Test engineer | `godot-qa-agent` | DELIVERY | GUT suites, deterministic tests, testability review |
| Build and release | `godot-devops-agent` | DELIVERY | Git LFS, CI/CD, headless builds, export matrix, artifacts |
| Adversarial gate | `godot-code-auditor` | gate | Audits every artifact; never produces what it audits |
| Gatekeeper (human) | `human-reviewer` | - | HUMAN GATE approvals and team-level escalations |

## Handoff artifacts

| Artifact | Producer -> Consumer | Required content |
|----------|----------------------|------------------|
| **T1 Plan** (`PLAN.md`) | tech-lead -> human | Idea brief, WBS, task DAG, milestones, risk register |
| **T2 Spec** (`specs/GDT-*.md`) | tech-lead -> pod agent | Work-item id, owner agent, acceptance criteria (machine-checkable), verification commands, affected paths, exit conditions |
| **T3 Implementation** | pod agent -> auditor | Files created/modified per the approved spec + self-review results |
| **T4 Audit verdict** | auditor -> producer, cc tech-lead | PASS/FAIL, findings with severity, remediation hints |
| **T5 Handoff report** | tech-lead -> human | Ledger summary, verification results, deviations (must be empty), open risks |

Rejection rule: an artifact missing a required field is rejected on sight without consuming an
audit cycle. Two malformed artifacts from the same role escalate to the human.

## Gate map

```
idea -> [tech-lead: elicitation + plan] -> HUMAN GATE (plan approved)
     -> [tech-lead: specs] -> spec validation -> assignment to pod
     -> [pod agent: Phase 1 discovery -> Phase 2 manifest] -> HUMAN GATE (manifest approved)
     -> [pod agent: Phase 4 implementation] -> [pod agent: Phase 5 self-review]
     -> [code-auditor: adversarial audit] -> PASS -> tech-lead integration audit -> T5 handoff
                                          -> FAIL -> back to producer (max 3 cycles)
```

## Irreversible actions in this ecosystem (always gated)

1. Migrating the save format of existing player saves.
2. `git lfs migrate` or any git history rewrite.
3. Publishing a release artifact or creating a release tag.
4. Overwriting `export_presets.cfg`, `project.godot`, or any CI secret.
5. Editor-time mutation of scenes or resources by a `@tool` script without `EditorUndoRedoManager`.

## Definition of ownership

- One agent owns each artifact. Two agents never write the same file in the same task.
- The auditor never remediates its own findings; the producer remediates and the auditor re-audits.
- The tech lead is the only writer of the ledger inside `MANIFEST.md`.

## Change Policy

Read-only ground truth. Changes are made by humans, or by an agent only through the full
5-Phase Protocol with an approved manifest that names this file. Every change bumps the version
and appends a change-log row.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1). | cs-agentic-system-architect |
