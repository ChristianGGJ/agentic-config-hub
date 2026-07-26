---
name: "render-pipeline-facts-context"
version: "1.1.0"
description: "Renderer choice, 2D batching rules and batch breakers, texture import and atlas facts, and the screen-reading requirements for 2D post-processing."
type: "context"
---

> READ-ONLY GROUND TRUTH for how pixels reach the screen in this project. The draw-call and
> material ceilings live in `performance-budgets.md`; this pack states the mechanics that make
> those ceilings reachable.
>
> Facts marked **VERIFY** are renderer- and version-specific and must be confirmed against the
> installed Godot 4.5 build before Wave 5 closes.

## Renderer

| Item | Value |
|------|-------|
| Project setting | `rendering/renderer/rendering_method` |
| Options | `forward_plus` (desktop Vulkan), `mobile` (Vulkan mobile), `gl_compatibility` (OpenGL 3.3 / ES 3.0 / WebGL 2) |
| Selected for this project | **`mobile`** primary, **`gl_compatibility`** fallback for very old hardware (approved 2026-07-25) |
| Consequence | The renderer decides which shader features and which post-processing paths are available. A shader authored for `forward_plus` may not compile under `gl_compatibility`. |

Rules:

1. A shader or effect is validated on **every** renderer the project ships with, not only the
   development one.
2. Changing the renderer is an architecture decision (it invalidates shader and batching
   assumptions), never an implementation detail.

## 2D batching

The renderer groups consecutive draw commands into batches. Fewer batches means fewer draw calls.
Batching is **order-dependent**: it only merges commands that are adjacent in draw order and share
state.

**Batch breakers** (each one starts a new draw call) - **VERIFY** the exact list for the selected
renderer in 4.5:

| Breaker | Note |
|---------|------|
| Different texture | The reason atlases exist: same atlas = same texture |
| Different material / shader | Includes different `ShaderMaterial` instances with the same shader but different uniform values, unless instance uniforms are used |
| Different blend mode | `CanvasItemMaterial.blend_mode` |
| A `Light2D` affecting the item | 2D lighting multiplies passes per light |
| `clip_children` / `CanvasGroup` | Forces an intermediate buffer |
| Different `CanvasLayer` | Layers render separately by design |
| Interleaved `z_index` | Alternating z-values between two textures defeats batching; group by texture within a z band |
| `BackBufferCopy` | Forces a screen copy at that point in the draw order |

Consequences for authoring:

1. Sprites that appear together on screen share an atlas.
2. Materials are **shared resources**: one `ShaderMaterial` instance reused by many nodes batches;
   one instance per node does not. Per-node variation uses instance shader uniforms
   (`set_instance_shader_parameter`) - **VERIFY** availability for 2D in 4.5.
3. Draw order is designed, not accidental: group by texture inside each z band.
4. UI and gameplay live on different `CanvasLayer`s; that separation is intentional and its cost
   is accepted.

## Texture import facts

The `.import` file next to each texture records the import settings. Relevant keys:

| Key | Meaning | Pixel-art value | Large art / photo value |
|-----|---------|-----------------|-------------------------|
| `compress/mode` | Lossless / Lossy / VRAM Compressed / VRAM Uncompressed / Basis Universal | **Lossless** | **VRAM Compressed** |
| `mipmaps/generate` | Generate mipmaps | **false** (no minification in 2D at scale 1.0) | true if the texture is ever minified |
| `process/fix_alpha_border` | Bleeds color into transparent pixels | **false** for hard-edged pixel art (**VERIFY** visual result) | true |
| `detect_3d/compress_to` | Auto-reimport if used in 3D | **disabled** | disabled |
| `process/premult_alpha` | Premultiplied alpha | only with a matching blend mode | as needed |

Filtering facts:

- Texture filtering in Godot 4 is a **node/material property**, not only an import setting:
  `CanvasItem.texture_filter` with the project default at
  `rendering/textures/canvas_textures/default_texture_filter`.
- Pixel art uses **Nearest**; smooth art uses **Linear**. Mixing both in one atlas forces
  per-node overrides and breaks batching.
- Pixel-perfect rendering additionally needs the window stretch settings
  (`display/window/stretch/mode = canvas_items` or `viewport`, `scale_mode = integer`) and
  `rendering/2d/snap/snap_2d_transforms_to_pixel` - **VERIFY** key names for 4.5.

## Atlases

| Fact | Detail |
|------|--------|
| Godot does **not** auto-pack arbitrary sprites into atlases at import | **VERIFY** for 4.5. Atlases are produced by an external packer or authored as sheets. |
| `AtlasTexture` | A resource pointing at a region of a larger texture; each sprite references the same underlying texture |
| Sprite sheets | `Sprite2D` with `region_enabled` + `region_rect`, or `AnimatedSprite2D` with a `SpriteFrames` resource |
| Tilemaps | `TileSetAtlasSource` already is an atlas; one source per sheet |
| Rule | Sprites drawn in the same frame belong in the same atlas; atlas membership follows on-screen co-occurrence, not folder structure |
| Rule | Atlas pages stay within the max texture size supported by the lowest target (**VERIFY**; 4096x4096 is a safe ceiling) |

## Screen-reading and post-processing (2D)

- Godot 4 removed the built-in `SCREEN_TEXTURE`. A canvas-item shader declares:
  `uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_nearest;`
  and samples it with `texture(screen_texture, SCREEN_UV)`.
- In **2D**, reading the screen requires a `BackBufferCopy` node placed before the reading item in
  draw order (or `copy_mode = COPY_MODE_VIEWPORT`) - **VERIFY** the exact requirement in 4.5.
- Full-screen effects are commonly a `ColorRect` with a `ShaderMaterial` on a dedicated
  `CanvasLayer`, or a `SubViewport` chain (see the viewport skill).
- Each screen read is a bandwidth cost; the budget allows **2** full-screen passes (see
  `performance-budgets.md`).

## Shader language facts

| Fact | Detail |
|------|--------|
| File type | `.gdshader` (text) or a `Shader` resource; visual shaders compile to the same language |
| First line | `shader_type canvas_item;` for 2D |
| Color uniforms | `uniform vec4 tint : source_color;` - `hint_color` is Godot 3 and invalid |
| Range uniforms | `uniform float strength : hint_range(0.0, 1.0) = 0.5;` |
| Built-ins (canvas_item) | `UV`, `COLOR`, `TEXTURE`, `TEXTURE_PIXEL_SIZE`, `SCREEN_UV`, `TIME`, `VERTEX`, `MODULATE` (**VERIFY** `MODULATE` availability) |
| Entry points | `vertex()`, `fragment()`, `light()` |
| Cost facts | Dependent texture reads, dynamic loops, and branches that diverge per pixel are the expensive constructs; `TIME`-driven math is cheap |

## VERIFY / REVIEW list

1. ~~REVIEW the renderer choice~~ - **RESOLVED 2026-07-25**: `mobile` primary with
   `gl_compatibility` fallback. Every shader ships validated on both.
2. **VERIFY** the batch-breaker list and instance-uniform support for 2D in the installed 4.5 build.
3. **VERIFY** `BackBufferCopy` requirements for `hint_screen_texture` in 2D.
4. **VERIFY** whether the installed version offers any built-in atlas packing.
5. **VERIFY** pixel-perfect project-setting key names and the max texture size of the lowest target.

## Change Policy

Read-only ground truth. Changes only through the 5-Phase Protocol with an approved manifest naming
this file; every change bumps the version. A shader or import change never silently alters a fact
in this pack - it escalates so the pack is updated first.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1). | cs-agentic-system-architect |
| 1.1.0 | 2026-07-25 | Renderer decision resolved at the Wave 1 gate: `mobile` primary, `gl_compatibility` fallback. | cs-agentic-system-architect |
