---
name: "godot-viewport-postfx"
description: "Use when a Godot 4 2D project needs render composition: rendering the world into a low-resolution SubViewport for pixel-perfect scaling, adding a full-screen post-process pass (CRT, bloom, colour grading), building a minimap or secondary camera view, ordering BackBufferCopy for screen-reading shaders, or validating the chain with viewport_chain_validator.py."
---

# Viewports and Post-Processing for Godot 4 2D

## Overview

Everything that happens *after* the sprites are drawn lives here: rendering the world at a fixed low
resolution and scaling it up by an integer factor, applying a full-screen effect, and showing a second
view of the world (minimap, security camera, portrait) without drawing the world twice by hand.

The two mistakes this skill exists to prevent:

1. **A screen-reading shader that renders nothing**, because 2D needs a `BackBufferCopy` earlier in draw
   order (rule W6).
2. **Silent bandwidth growth**, because each full-screen pass re-reads and re-writes every pixel. The
   budget is **2 passes** (`context/performance-budgets.md`), and it is spent quickly.

Shader authoring belongs to the shader skill; batching to the batching skill. This skill owns the
**chain**: which viewport renders what, at what size, in which order, updated how often.

## Workflow 1: pixel-perfect low-resolution rendering

**Goal:** crisp pixel art at any window size.

1. **Phase 1 (read-only)** - read `context/render-pipeline-facts.md` (renderer, pixel-perfect settings)
   and `context/performance-budgets.md`.
2. Choose a **base resolution** (e.g. 640x360) and render the world into a `SubViewport` of that size,
   displayed by a `SubViewportContainer` with stretch.
3. Keep the window an **integer multiple** of the base (1280x720 = 2x). Non-integer scales resample and
   produce uneven pixels - rule W8 flags it.
4. Set filtering to Nearest and enable the project's pixel-snap settings (VERIFY key names for 4.5).
5. Declare the chain and validate:

   ```bash
   python scripts/viewport_chain_validator.py postfx_chain.json --max-passes 2
   ```

6. **Verify:** validator PASS; a screenshot at 1x and 2x shows identical pixel patterns, no shimmer when
   the camera moves.

## Workflow 2: add a full-screen post-process pass

**Goal:** one more effect without breaking the pass budget.

1. Count the existing passes first. If two exist, this workflow is a **merge**, not an addition.
2. Build the pass as a `ColorRect` with a `ShaderMaterial` on a dedicated `CanvasLayer` above gameplay.
3. If the shader reads the screen (`hint_screen_texture`), add a `BackBufferCopy` with a **lower order**.
   Without it the read returns nothing - the single most common "my shader does nothing" cause in 2D.
4. Give every chain node an explicit **order**. Two nodes sharing an order is undefined draw order
   (rule W7) and the bug appears on another machine.
5. Add an `amount` uniform so the effect can be faded out for a low-spec or accessibility setting
   without unloading the material (see `assets/crt.gdshader`).
6. **Verify:** validator PASS, shader linter clean, and a capture at maximum density shows no new budget
   breach (profiling skill).

## Workflow 3: minimap or secondary view

**Goal:** a second view of the world that costs only what it must.

1. Add a `SubViewport` sized to the display area (a 160x160 minimap is 160x160, not 640x360 - rule W9).
2. Give it its own `Camera2D` and its own content root: either a lightweight representation (dots on a
   texture) or the real world with a culling mask.
3. Set `update_mode` deliberately:

   | Mode | Use |
   |------|-----|
   | `always` | Only the main world view |
   | `when_visible` | Minimaps, portraits, anything hidden part of the time |
   | `once` | Static renders (a paper-doll preview after equipment changes) |
   | `disabled` + manual update | Fully event-driven views |

   `always` on a secondary viewport re-renders it every frame forever - rule W4.
4. Prefer a **cheap representation** over re-rendering the world: a minimap of coloured dots costs a
   fraction of a second world pass.
5. **Verify:** validator PASS; a capture with the minimap visible and hidden shows the difference the
   update mode is supposed to buy.

## Rule reference (viewport_chain_validator.py)

| Rule | Finding | Severity |
|------|---------|----------|
| W1 | Malformed spec or node | ERROR |
| W2 | Unknown node type | ERROR |
| W3 | Container references an unknown viewport | ERROR |
| W4 | Missing `update_mode`, or `always` on a secondary viewport | WARN |
| W5 | More full-screen passes than the ceiling | ERROR |
| W6 | Screen read with no earlier `BackBufferCopy` | ERROR |
| W7 | Two nodes sharing an order value | WARN |
| W8 | Window not an integer multiple of the base resolution | WARN |
| W9 | Viewport larger than the window | WARN |
| W10 | Viewport with no children and no camera | WARN |
| W11 | Viewport never referenced (orphan) | WARN |

## Tools

```bash
python scripts/viewport_chain_validator.py --help
python scripts/viewport_chain_validator.py assets/postfx_chain.example.json --json | python -m json.tool > /dev/null
```

## References

| File | Contents |
|------|----------|
| `references/viewport_composition.md` | SubViewport mechanics, stretch modes, update modes, camera and culling, ViewportTexture consumers, input routing, and the cost model per pass |
| `references/postfx_recipes.md` | CRT, bloom, colour grading, transitions and shockwaves: how each is built, its pass cost, and how to merge two passes into one shader |

## Assets

| File | Use |
|------|-----|
| `assets/postfx_chain.example.json` | A validated chain: low-res world viewport, minimap, one CRT pass with its `BackBufferCopy` |
| `assets/crt.gdshader` | The CRT pass itself: one screen read, scanlines, vignette, tint, with a global `amount` fade |

## Anti-patterns this skill refuses to produce

- A screen-reading shader with no `BackBufferCopy` earlier in draw order.
- A third full-screen pass added without merging or dropping one.
- A non-integer window scale in a pixel-art project.
- `update_mode = always` on a minimap or any secondary viewport.
- A minimap that re-renders the whole world when dots on a texture would do.
- Chain nodes with no declared order, so draw order depends on tree accident.
- A post-process effect with no way to disable it for low-spec or accessibility.

## Success criteria

1. `viewport_chain_validator.py` reports **PASS** for the project's chain spec.
2. Full-screen passes <= 2, each justified in the work-item spec.
3. Every screen-reading pass has its `BackBufferCopy`, and every node has an explicit order.
4. Window scale is an integer multiple of the base resolution, verified by identical pixel patterns at
   1x and 2x.
5. Every post-process effect can be faded or disabled from settings.
