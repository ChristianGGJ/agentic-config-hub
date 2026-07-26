## Atlas Strategy and Import Settings

How to decide what goes in which atlas, how big a page may be, and which import settings keep pixel art
crisp instead of quietly blurring it.

---

## 1. Atlas membership follows co-occurrence

The question is never "what kind of thing is this?" but **"what is on screen at the same time?"**

| Atlas | Contents | Why |
|-------|----------|-----|
| `atlas_env` | Tileset, props, background elements | Drawn in the lowest z bands, always together |
| `atlas_actors` | Player, enemies, NPCs | Drawn in the actor band, always together |
| `atlas_fx` | Projectiles, sparks, muzzle flashes, dust | Drawn above actors, always together |
| `atlas_ui` | HUD frames, icons, buttons | Different canvas layer, never mixes with gameplay |
| `font_main` | Font texture (engine-managed) | Cannot be atlased with UI art; the one accepted extra call |

Fonts are the standard exception: the engine owns the font texture, so a UI-to-text break is expected.
MSDF fonts scale without a per-size page - worth it for a UI that scales.

---

## 2. Page sizing

| Rule | Reason |
|------|--------|
| Keep pages within the max texture size of the lowest target (4096 is safe; VERIFY) | Above it, the texture fails to load or is downscaled on some hardware |
| Prefer several 2048 pages to one 8192 page | Better fit in memory, less waste, faster partial loads |
| Group by co-occurrence first, then fill space | An efficiently packed atlas of things never drawn together saves nothing |
| Leave 1-2 px padding around each sprite | Prevents bleeding between neighbours when filtering or scaling |
| Reserve space for outline effects | An outline shader samples outside the sprite; without margin it clips (see the shader skill) |

`import_settings_auditor.py` reads PNG dimensions from the file header, so an oversized page is an ERROR
before anyone loads the project.

---

## 3. Atlas mechanics in Godot 4

| Mechanism | Use for |
|-----------|---------|
| `AtlasTexture` resource | Individual sprites carved from a page; each references the same underlying texture |
| `Sprite2D` with `region_enabled` | Simple sheet slicing without extra resources |
| `SpriteFrames` (AnimatedSprite2D) | Animation frames from one sheet |
| `TileSetAtlasSource` | Tilemaps - already an atlas; one source per sheet |

Godot 4 does **not** pack arbitrary sprites into atlases at import (VERIFY for 4.5). Pages come from an
external packer or are authored as sheets, which means atlas layout is a **decision recorded in the
plan**, not an import setting.

---

## 4. Import settings by profile

| Setting | pixel-art | smooth | Why it matters |
|---------|-----------|--------|----------------|
| `compress/mode` | Lossless | VRAM Compressed for large art | Lossy destroys pixel edges; lossless wastes VRAM on photos |
| `mipmaps/generate` | false | true when minified | Mipmaps blur minified pixel art and cost ~33% memory |
| `process/fix_alpha_border` | false (VERIFY visually) | true | Bleeds colour into transparent pixels; helps filtering, can dirty hard edges |
| `detect_3d/compress_to` | 0 (off) | 0 (off) | Otherwise using the texture in 3D silently re-imports it and the art changes |
| Filter (node/material or project default) | Nearest | Linear | Filtering is a node/material property in Godot 4, not only an import setting |

Facts that make these settings a contract rather than a preference:

1. `.import` files are **committed**. A missing one means the next machine re-imports with defaults.
2. Mixing nearest and linear inside one atlas forces per-node overrides, which breaks batching.
3. Pixel-perfect rendering also needs the window stretch settings and 2D transform snapping
   (`context/render-pipeline-facts.md`, VERIFY key names).

---

## 5. Compression modes (VERIFY the numbers)

| Mode | Value | Use |
|------|-------|-----|
| Lossless | 0 | Pixel art, UI, anything with hard edges |
| Lossy | 1 | Rarely; visible artifacts on edges |
| VRAM Compressed | 2 | Large smooth art, backgrounds, photos |
| VRAM Uncompressed | 3 | When quality matters more than memory |
| Basis Universal | 4 | Cross-platform compressed distribution |

The auditor maps numbers to names in its report so a diff of `.import` files is readable. Confirm the
mapping against the installed build before treating a number as authoritative.

---

## 6. Migration: introducing atlases into an existing project

1. Capture the current draw calls (profiling skill) - the baseline.
2. Write the inventory for the worst frame; run the estimator; read the atlas candidates.
3. Merge **one** candidate pair, re-import, fix the sprite references (`AtlasTexture` or region).
4. Re-estimate and re-capture. One merge at a time keeps the cause of each improvement visible.
5. Stop when the estimate is under the ceiling with margin; further merges cost art-pipeline friction
   for no measurable gain.

---

## 7. Checklist before handoff

- [ ] Every atlas groups sprites that are drawn in the same frame.
- [ ] Pages within the max texture size; padding present; outline margin where needed.
- [ ] `.import` files committed and matching the project profile (auditor exits 0).
- [ ] One filtering mode per atlas; no per-node overrides added to compensate.
- [ ] Fonts accepted as their own texture; MSDF considered if the UI scales.
- [ ] Estimator under the ceiling and a capture that agrees.
