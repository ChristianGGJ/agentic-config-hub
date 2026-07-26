---
name: "godot-shader-2d"
description: "Use when authoring or fixing 2D shaders in Godot 4: canvas_item shaders for hit flash, dissolve, outline, water or heat distortion, palette swap and screen reads; converting Godot 3 shaders (hint_color, SCREEN_TEXTURE) to Godot 4; controlling per-pixel cost; or linting .gdshader files with shader_linter.py."
---

# 2D Shaders for Godot 4 (canvas_item)

## Overview

Most of what players call "polish" is shader work: the white flash on impact, the dissolve when an enemy
dies, the outline on a selected unit, the heat shimmer over lava. Each is a few lines running on the GPU -
and each can quietly cost more than the entire script budget if it samples the screen, branches per pixel,
or loops with a dynamic bound.

This skill owns **writing canvas_item shaders and controlling their per-pixel cost**. Draw-call and
material batching belong to the batching skill; viewport composition and post-process chains belong to the
viewport skill.

## Godot 4 facts that break Godot 3 shaders

| Godot 3 | Godot 4 | Consequence |
|---------|---------|-------------|
| `uniform vec4 c : hint_color;` | `uniform vec4 c : source_color;` | Does not compile |
| builtin `SCREEN_TEXTURE` | `uniform sampler2D screen_texture : hint_screen_texture;` | Does not compile |
| builtin `DEPTH_TEXTURE` | `uniform sampler2D depth_texture : hint_depth_texture;` | Does not compile |
| `NORMALMAP` | `NORMAL_MAP` | Does not compile |
| `hint_black` / `hint_white` | `hint_default_black` / `hint_default_white` | Does not compile |

Additionally, in **2D** a screen read requires a `BackBufferCopy` node before the reading item in draw
order (VERIFY for the installed build, per `context/render-pipeline-facts.md`). A screen-reading shader
that "shows nothing" is almost always a missing back buffer, not a broken shader.

## Workflow 1: author a new 2D effect

**Goal:** an effect that compiles on every shipped renderer and stays inside the fill budget.

1. **Phase 1 (read-only)** - read `context/render-pipeline-facts.md` (renderer choice: `mobile` primary,
   `gl_compatibility` fallback) and `context/performance-budgets.md` (2 full-screen passes max).
2. Start from the closest asset (`hit_flash`, `dissolve`, `outline`, `water_distortion`) rather than a
   blank file - each already carries the correct uniform hints and cost profile.
3. Declare uniforms with **hints and defaults**: `source_color` for colors, `hint_range(min, max)` for
   floats, a default value for everything (the material must look right the moment it is assigned).
4. Keep the fragment body branch-light and loop-free. Prefer `mix`, `step`, `smoothstep`, and arithmetic
   over `if`.
5. Lint:

   ```bash
   python scripts/shader_linter.py shaders/ --max-texture-reads 4
   ```

6. Compile-test on **every** shipped renderer, not just the development one.
7. **Verify:** a T1 capture with the effect at maximum on-screen density shows no new budget breach
   (profiling skill), and the material is shared rather than duplicated per node.

## Workflow 2: port a Godot 3 shader

**Goal:** a shader that compiles and looks the same.

1. Run the linter first - it lists every Godot 3 construct with its Godot 4 replacement (rule H2).
2. Apply the table above mechanically.
3. For a screen read: declare the `hint_screen_texture` uniform, add the `BackBufferCopy` node, and check
   `repeat_disable` + a filter hint so sampling outside the area does not smear.
4. Re-check uniform hints: Godot 3 shaders often lack `hint_range`, so designers had no sliders.
5. **Verify:** linter clean, visual A/B against a screenshot of the old behavior, and both renderers
   compile.

## Workflow 3: cut the cost of an expensive effect

**Goal:** keep the look, lose the fill cost.

Apply in this order - the first two usually suffice:

| Step | Change | Typical win |
|------|--------|-------------|
| 1 | Remove screen reads you do not need (a color overlay does not need the screen) | Large: each read is full-screen bandwidth |
| 2 | Reduce texture reads; pack masks into unused channels of one texture | Large |
| 3 | Replace a loop with a fixed small number of unrolled reads | Medium |
| 4 | Move per-vertex-constant math from `fragment()` to `vertex()` | Medium on large quads |
| 5 | Replace `if` on a varying with `mix`/`step` | Small but free |
| 6 | Shrink the affected area (smaller quad, tighter particle rect) | Proportional to pixels |
| 7 | Drop the effect on the lowest tier behind a settings flag | Whatever it cost |

Then re-capture. A shader change is judged by the capture, not by how clever the code reads.

## Rule reference (shader_linter.py)

| Rule | Finding | Severity | Fix |
|------|---------|----------|-----|
| H1 | No `shader_type` | BLOCKING | `shader_type canvas_item;` first |
| H2 | Godot 3 construct | BLOCKING | Apply the conversion table |
| H3 | Screen sampler without `hint_screen_texture` | BLOCKING | Declare the hint (and add `BackBufferCopy`) |
| H4 | `shader_type` other than `canvas_item` | ADVISORY | 2D project; widen with `--allow-types` if intentional |
| H5 | float uniform without `hint_range` | ADVISORY | Add the range so designers get a slider |
| H6 | Uniform without a default | ADVISORY | Give it a sane default |
| H7 | Unused uniform | ADVISORY | Use it or delete it |
| H8 | Loop with a non-constant bound | BLOCKING | Use a `const int` or a literal |
| H9 | Texture read inside a loop | ADVISORY | Hoist it out, or reduce iterations |
| H10 | More reads than `--max-texture-reads` | ADVISORY | Pack channels; or declare the exception (outlines legitimately need 5) |

## Tools

| Tool | Purpose |
|------|---------|
| `scripts/shader_linter.py` | Lint `.gdshader` files for H1-H10, print a per-shader stats table (type, uniforms, texture reads, loops); `--json` for CI |

```bash
python scripts/shader_linter.py --help
python scripts/shader_linter.py shaders/ --json | python -m json.tool > /dev/null
python scripts/shader_linter.py shaders/outline.gdshader --max-texture-reads 6
```

## References

| File | Contents |
|------|----------|
| `references/canvas_item_shader_reference.md` | Structure, built-ins, uniform hints, render modes, the Godot 3 -> 4 conversion table, screen-read setup, and recipes (flash, dissolve, outline, distortion, palette swap, shockwave) |
| `references/shader_cost_model.md` | What costs what on the GPU, dependent reads, branching and loops, overdraw, vertex-vs-fragment placement, measuring a shader's real cost, and per-tier degradation |

## Assets

| File | Effect |
|------|--------|
| `assets/hit_flash.gdshader` | Damage flash: one read, no branches, tween-driven |
| `assets/dissolve.gdshader` | Noise dissolve with a burning edge, two reads |
| `assets/outline.gdshader` | Four-direction outline (documents its expected H10 advisory) |
| `assets/water_distortion.gdshader` | Screen-reading refraction with the required `hint_screen_texture` setup documented |

## Anti-patterns this skill refuses to produce

- Godot 3 constructs (`hint_color`, builtin `SCREEN_TEXTURE`) in new code.
- A screen read added for an effect that does not need the screen.
- Loops with uniform-driven bounds in a fragment shader.
- Uniforms with no hints and no defaults, leaving designers to guess.
- One `ShaderMaterial` instance per node where a shared material plus instance uniforms would batch.
- An effect shipped without checking the second renderer.
- A shader tuned by eye and shipped without a capture at maximum on-screen density.

## Success criteria

1. `shader_linter.py` reports **zero BLOCKING** findings for every file in `shaders/`.
2. Every shipped shader compiles on both the `mobile` and `gl_compatibility` renderers.
3. Full-screen passes stay within the budget of 2; every screen read is justified in the work-item spec.
4. A T1 capture at maximum effect density shows no category over budget and zero new stutters.
