---
name: "godot-batching-texture-pipeline"
description: "Use when a Godot 4 2D scene submits too many draw calls or its textures are imported wrong: planning atlases from what is drawn together, finding batch breakers (texture, material, blend mode, z-index interleaving, 2D lights), sharing materials with instance uniforms, or auditing .import settings for pixel art with draw_call_estimator.py and import_settings_auditor.py."
---

# Batching and Texture Pipeline for Godot 4 2D

## Overview

Draw calls are the 2D cost nobody sees until the frame budget breaks. A scene with 125 sprites can
submit 8 draw calls or 125, and the difference is entirely in **what shares state and what is adjacent
in draw order**. This skill owns that: atlas planning, batch breakers, material sharing, and the import
settings that decide whether a sprite is crisp or blurry and how much VRAM it costs.

Shader authoring belongs to the shader skill; viewport composition to the viewport skill; measuring the
real cost to the profiling skill. This skill decides **how many calls the scene should need**, before
anyone measures.

## The batch rule

The renderer merges **consecutive** draw commands that share state. A batch breaks on:

| Breaker | Consequence |
|---------|-------------|
| Different texture | The reason atlases exist |
| Different material / shader | Including two `ShaderMaterial` instances of the same shader |
| Different blend mode | Additive effects interleaved with normal sprites |
| A `Light2D` affecting the item | Extra pass per light |
| `clip_children` / `CanvasGroup` | Intermediate buffer |
| Different `CanvasLayer` | Separate by design (UI vs gameplay) |
| Interleaved `z_index` (A, B, A) | Order defeats grouping |

Two consequences that drive every decision here: **atlas membership follows on-screen co-occurrence**,
not folder structure; and **materials are shared resources**, so one instance reused by 40 nodes batches
while 40 instances do not.

## Workflow 1: plan atlases before authoring art

**Goal:** an atlas layout that makes the worst frame cheap.

1. **Phase 1 (read-only)** - read `context/render-pipeline-facts.md` (batch breakers, renderer) and
   `context/performance-budgets.md` (300 draw calls, 25 materials on T1).
2. Write the **scene inventory** for the worst-case frame: every item that draws, in draw order within
   each z band, with its texture, material, blend, layer, and light flag. Start from
   `assets/scene_inventory.example.json`.
3. Estimate:

   ```bash
   python scripts/draw_call_estimator.py scene_inventory.json --ceiling 300
   ```

4. Read the **atlas candidates** section: textures that break batches against each other are the pairs
   worth merging. Merge by co-occurrence, then re-estimate.
5. Fix interleaving (E3) by grouping textures contiguously inside each z band - free, no art change.
6. **Verify:** estimate under the ceiling, then confirm with a real capture (profiling skill). The
   estimate plans; the capture decides.

## Workflow 2: audit import settings

**Goal:** crisp pixel art, no wasted VRAM, no silent re-imports.

1. Run the auditor over the asset tree:

   ```bash
   python scripts/import_settings_auditor.py assets/ --profile pixel-art --max-dimension 4096
   ```

2. Fix by rule: mipmaps off (M1), lossless compression (M2), `detect_3d/compress_to=0` (M3),
   `fix_alpha_border` off for hard-edged art (M4), oversized pages split (M6).
3. Commit the `.import` files. They are part of the asset contract: a missing one means the next machine
   re-imports with defaults, and the art changes without a code change.
4. **Verify:** auditor exits 0; sprites are pixel-exact at scale 1.0; VRAM within the 512 MB ceiling.

## Workflow 3: share materials instead of duplicating them

**Goal:** per-node variation without per-node draw calls.

1. Find nodes that use the same shader with different values. Each unique material instance is a batch
   break (E7).
2. Convert the varying uniforms to **instance uniforms**:

   ```glsl
   instance uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;
   ```

   ```gdscript
   sprite.set_instance_shader_parameter("flash_amount", 1.0)
   ```

   VERIFY instance-uniform support for 2D in the installed 4.5 build
   (`context/render-pipeline-facts.md`). Where unsupported, duplicate the material only for the few
   nodes that need it and record the extra calls in the spec.
3. **Verify:** distinct material count within `--max-materials`; estimate and capture both improved.

## Rule reference

**`draw_call_estimator.py`** (E1-E7): draw calls over ceiling, texture change between adjacent items
(atlas candidate), interleaved textures inside a z band, too many distinct materials, too many lit
items, `clip_children` buffers, and per-instance materials on multi-instance items.

**`import_settings_auditor.py`** (M1-M8): mipmaps under pixel-art, disallowed compression mode,
`detect_3d` re-import risk, alpha-border bleed, missing `.import`, PNG dimension over the max (read from
the file header), unparseable `.import`, and lossless compression on large smooth textures.

## Tools

```bash
python scripts/draw_call_estimator.py --help
python scripts/draw_call_estimator.py assets/scene_inventory.example.json --json | python -m json.tool > /dev/null
python scripts/import_settings_auditor.py --help
python scripts/import_settings_auditor.py assets/ --profile smooth --fail-on any
```

## References

| File | Contents |
|------|----------|
| `references/batching_rules.md` | Draw order and state changes in depth, z-band grouping, canvas layers, light cost, material sharing, and the measurement loop |
| `references/atlas_and_import.md` | Atlas strategy by co-occurrence, page sizing, `AtlasTexture` vs sheets vs tileset sources, per-profile import settings, font and UI exceptions |

## Assets

| File | Use |
|------|-----|
| `assets/scene_inventory.example.json` | Worst-case combat frame (125 sprites, 8 estimated draw calls) - the input shape for the estimator |

## Anti-patterns this skill refuses to produce

- One `ShaderMaterial` instance per node where instance uniforms would do.
- Atlases organized by folder ("all enemies") instead of by what draws together.
- Additive effects interleaved with normal sprites in the same z band.
- Pixel art with mipmaps, linear filtering, or lossy compression.
- `detect_3d/compress_to` left enabled, so a texture silently re-imports.
- Atlas pages above the lowest target's maximum texture size.
- Committing art without its `.import` file.
- Declaring a draw-call improvement from the estimator alone, with no capture.

## Success criteria

1. Estimated draw calls for the worst-case frame are **within the ceiling** (300 on T1), and a real
   capture agrees.
2. `import_settings_auditor.py` exits 0 for `assets/` under the project profile.
3. Distinct materials rendered per frame are within budget (25 on T1); variation uses instance uniforms.
4. Every atlas page is within the maximum texture size, and atlas membership matches co-occurrence.
