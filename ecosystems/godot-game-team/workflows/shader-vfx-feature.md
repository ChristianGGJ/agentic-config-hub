---
name: "shader-vfx-feature"
version: "1.0.0"
description: "Author a 2D shader or visual effect: pass-budget check, shader lint, both-renderer compile, draw-call impact, and a capture at maximum on-screen density."
type: "workflow"
---

# Shader / VFX Feature

The flow for everything players call polish: hit flash, dissolve, outline, distortion, screen effects.

## Purpose

A visual effect is cheap to write and easy to make expensive. This flow keeps four facts checked:

1. The pass budget is **two** full-screen passes. A third means merging or dropping, decided before
   authoring.
2. A screen-reading shader needs a `BackBufferCopy` earlier in draw order, or it renders nothing.
3. The effect must compile on **every** shipped renderer, not just the development one.
4. Draw calls and materials stay inside the ceiling; a shared material batches, forty instances do not.

## Actors

- **godot-graphics-agent** (primary): authors the shader, plans the atlas and material sharing, builds the
  chain.
- **godot-gameplay-agent**: owns the signal that triggers the effect; not touched by this flow.
- **godot-performance-agent** (consulted): owns the capture verdict when the effect is fill-heavy.
- **godot-code-auditor**: adversarial gate.
- **human-reviewer**: HUMAN GATE on the manifest; per-action order for re-importing existing art or adding
  a pass.

## Gate map

```mermaid
graph TD
    discovery["1. Discovery (read-only): count passes + materials"] --> design["2. Design the effect + cost profile"]
    design --> manifest["3. Change manifest"]
    manifest --> gate{"4. HUMAN GATE"}
    gate -- rejected --> design
    gate -- approved --> author["5. Author the shader"]
    author --> lint["6. Shader lint"]
    lint --> renderers["7. Compile on both renderers"]
    renderers --> chain["8. Chain / BackBufferCopy check"]
    chain --> drawcalls["9. Draw-call + import audit"]
    drawcalls --> capture["10. Capture at max density"]
    capture --> audit["11. Adversarial audit"]
```

## Rollback Plan

- **If the shader fails on a renderer:** delete the shader and its material assignment; the effect is not
  shipped half-supported.
- **If an import change altered existing art wrongly:** restore the `.import` files from git and re-import;
  this is why import changes to existing art are gated.
- **If an atlas merge broke references:** `git checkout` the sprite references and the atlas resources named
  in the manifest - the merge is a COSTLY action with that rollback approved in advance.

## Escalation

- **Escalation contact:** `godot-tech-lead`; `human-reviewer` for gated settings and art re-imports.
- **Escalation trigger:** the effect needs a third full-screen pass, it cannot meet the tier budget, the
  renderer choice blocks it, a `VERIFY` render fact is unconfirmed, or 3 cycles exhausted.

## Exit conditions

`max_iterations` 3 author-and-validate cycles; `no_progress` 2 cycles with the same linter findings or no
cost reduction; `oscillation` the same shader change applied and reverted twice; `budget` 30 tool calls /
15 minutes per item; `success_predicate` shader lint zero BLOCKING, chain validator PASS, import auditor
exit 0, draw calls within ceiling, both renderers compile, capture with no new breach;
`escalation_trigger` as above.

## Workflow Schema (JSON Definition)

```json
{
  "name": "shader-vfx-feature",
  "version": "1.0.0",
  "steps": [
    {
      "id": "discovery",
      "type": "action",
      "description": "DISCOVERY (read-only): read the spec and the render packs; count existing full-screen passes and distinct materials; estimate current draw calls; audit current import settings. No writes.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": []
    },
    {
      "id": "design-effect",
      "type": "action",
      "description": "Design the effect and its cost profile: texture reads, branches, whether it needs a screen read, whether it is a full-screen pass or a per-sprite material, and how it degrades on the lowest tier.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["discovery"]
    },
    {
      "id": "manifest",
      "type": "action",
      "description": "MANIFEST: the shader files, the material sharing plan, any .import changes, the chain spec changes, the pass-budget impact, the risks, and the rollback plan.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 2,
      "depends_on": ["design-effect"]
    },
    {
      "id": "human-approval",
      "type": "gate",
      "description": "HUMAN GATE: hard stop. The human approves the manifest. Re-importing existing art and adding a full-screen pass require an explicit per-action order at this gate.",
      "irreversible": false,
      "requires_approval": true,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["manifest"]
    },
    {
      "id": "author-shader",
      "type": "action",
      "description": "IMPLEMENTATION: author the .gdshader with Godot 4 syntax (source_color, hint_range with defaults, hint_screen_texture for screen reads) and an amount uniform so the effect can be faded for low-spec or accessibility.",
      "irreversible": true,
      "requires_approval": false,
      "rollback": "Delete the shader files created in this run and revert the material assignments listed in the manifest.",
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["human-approval"]
    },
    {
      "id": "shader-lint",
      "type": "check",
      "description": "Run shader_linter.py: shader_type declared, no Godot 3 constructs, screen samplers hinted, no dynamic loop bound, texture reads counted against the threshold.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["author-shader"]
    },
    {
      "id": "renderer-compile",
      "type": "check",
      "description": "Compile and render the effect on EVERY shipped renderer (mobile primary, gl_compatibility fallback). An effect validated on one renderer is not shippable.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["shader-lint"]
    },
    {
      "id": "chain-validation",
      "type": "check",
      "description": "Run viewport_chain_validator.py: full-screen passes within the ceiling, every screen read backed by an earlier BackBufferCopy, explicit order on every node, integer window scale.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["renderer-compile"]
    },
    {
      "id": "batching-and-import-audit",
      "type": "check",
      "description": "Run draw_call_estimator.py on the worst-frame inventory and import_settings_auditor.py over the touched textures: draw calls and materials inside budget, pixel-art profile respected, no oversized atlas page.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "retry",
      "max_retries": 3,
      "depends_on": ["chain-validation"]
    },
    {
      "id": "capture-max-density",
      "type": "check",
      "description": "Capture 60 s on T1 with the effect at MAXIMUM on-screen density and compare against the effect-disabled baseline: no category over budget, zero stutters, draw calls within ceiling.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["batching-and-import-audit"]
    },
    {
      "id": "adversarial-audit",
      "type": "check",
      "description": "SELF-REVIEW & HANDOFF: godot-code-auditor re-runs the linter, the validators and the capture check independently, verifies both renderers were tested, and issues PASS or FAIL.",
      "irreversible": false,
      "requires_approval": false,
      "rollback": null,
      "on_failure": "escalate",
      "max_retries": 0,
      "depends_on": ["capture-max-density"]
    }
  ],
  "escalation": {
    "contact": "godot-tech-lead",
    "trigger": "A third full-screen pass is needed, the effect cannot meet the tier budget, the renderer choice blocks it, a VERIFY render fact is unconfirmed, or 3 cycles exhausted. Art re-imports and gated settings escalate to human-reviewer."
  }
}
```
