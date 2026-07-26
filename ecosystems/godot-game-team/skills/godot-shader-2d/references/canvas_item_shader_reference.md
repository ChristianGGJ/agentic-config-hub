# canvas_item Shader Reference (Godot 4)

Structure, built-ins, hints, and the recipes that cover most 2D needs. Everything here targets
`shader_type canvas_item;` - the 2D shader type.

---

## 1. Anatomy

```glsl
shader_type canvas_item;               // must be the first statement
render_mode blend_mix, unshaded;       // optional; see the render-mode table

uniform vec4 tint : source_color = vec4(1.0);
uniform float amount : hint_range(0.0, 1.0) = 0.5;

void vertex() {                        // optional: per-vertex work
    VERTEX += vec2(0.0, sin(TIME) * 2.0);
}

void fragment() {                      // the usual place for 2D effects
    vec4 tex = texture(TEXTURE, UV);
    COLOR = vec4(mix(tex.rgb, tint.rgb, amount), tex.a);
}

void light() { }                       // optional: custom 2D lighting
```

---

## 2. Built-ins worth knowing (canvas_item)

| Built-in | Meaning |
|----------|---------|
| `UV` | Texture coordinates of the current fragment |
| `COLOR` | Output color (in `fragment`), vertex color (in `vertex`) |
| `TEXTURE` | The node's texture |
| `TEXTURE_PIXEL_SIZE` | Size of one texel in UV units - the basis of every neighbor read |
| `SCREEN_UV` | Fragment position in screen space (0..1) |
| `TIME` | Seconds since start; the cheapest animation source |
| `VERTEX` | Vertex position in local space (in `vertex`) |
| `MODULATE` | The node's modulate color (VERIFY availability for the installed 4.5 build) |
| `FRAGCOORD` | Window-space fragment coordinate |

`TEXTURE_PIXEL_SIZE` is what makes an effect resolution-independent: `offset = TEXTURE_PIXEL_SIZE * width`
gives the same visual width on any sprite size.

---

## 3. Uniform hints

| Hint | Applies to | Why |
|------|-----------|-----|
| `source_color` | `vec4`/`vec3` colors | Correct color-space handling and a color picker in the inspector |
| `hint_range(min, max)` | `float`/`int` | An editor slider plus a declared valid interval |
| `hint_range(min, max, step)` | `float`/`int` | Quantized slider |
| `hint_screen_texture` | `sampler2D` | Marks the sampler as the screen read (replaces Godot 3's builtin) |
| `hint_depth_texture` | `sampler2D` | Depth read |
| `hint_normal` | `sampler2D` | Normal map sampling |
| `repeat_enable` / `repeat_disable` | `sampler2D` | Tiling behavior; `repeat_disable` prevents edge smearing on screen reads |
| `filter_nearest` / `filter_linear` | `sampler2D` | Sampling filter; `filter_nearest` keeps pixel art crisp |
| `instance` (qualifier) | any uniform | Per-node value while the material stays shared - the key to batching with variation |

Rule: every float gets a range, every uniform gets a default, every color gets `source_color`. The linter
enforces it (H5/H6) because a material that looks broken on assignment gets "fixed" by duplicating it -
which then breaks batching.

---

## 4. Render modes (canvas_item)

| Mode | Effect |
|------|--------|
| `blend_mix` (default) | Standard alpha blending |
| `blend_add` | Additive - glows, light shafts |
| `blend_sub` | Subtractive |
| `blend_mul` | Multiplicative - shadows, darkening |
| `blend_premul_alpha` | Premultiplied alpha (requires matching import setting) |
| `unshaded` | Skip 2D lighting entirely - cheaper, and correct for UI |
| `light_only` | Draw only where lit |
| `skip_vertex_transform` | You handle the transform yourself (rare) |

A different blend mode **breaks batching** (`context/render-pipeline-facts.md`): group additive effects
together in draw order rather than interleaving them with normal sprites.

---

## 5. Screen reads in 2D (the part that trips everyone)

```glsl
uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear;

void fragment() {
    vec3 behind = texture(screen_texture, SCREEN_UV).rgb;
    COLOR = vec4(behind * 0.5, 1.0);
}
```

Requirements:

1. The uniform + `hint_screen_texture` (the builtin `SCREEN_TEXTURE` is gone).
2. A **`BackBufferCopy`** node earlier in draw order, covering at least the read area (VERIFY the exact
   requirement for 4.5). Without it: nothing, or garbage.
3. `repeat_disable`, so distortion sampling past the edge does not wrap.
4. Budget: 2 full-screen passes total. A screen read inside many small sprites is worse than one
   full-screen pass - the copy happens per `BackBufferCopy`, and bandwidth adds up.

---

## 6. Recipes

**Hit flash** - `mix` toward a color, preserve alpha. One read. See `assets/hit_flash.gdshader`.

**Dissolve** - noise texture + `step(threshold, noise)` for alpha, `smoothstep` for the burning edge. Two
reads. See `assets/dissolve.gdshader`.

**Outline** - four neighbor alpha reads, `max` them, subtract the center alpha. Needs sprite padding. Five
reads (declared exception to H10). See `assets/outline.gdshader`.

**Water / heat distortion** - scrolling noise offsets `SCREEN_UV`. Needs the screen read setup above. See
`assets/water_distortion.gdshader`.

**Palette swap** - index into a 1D palette texture:

```glsl
uniform sampler2D palette : filter_nearest, repeat_disable;
uniform float palette_row : hint_range(0.0, 1.0) = 0.0;

void fragment() {
    vec4 tex = texture(TEXTURE, UV);
    // The sprite's red channel encodes the palette index.
    vec3 swapped = texture(palette, vec2(tex.r, palette_row)).rgb;
    COLOR = vec4(swapped, tex.a);
}
```

Two reads, and one material serves every recolored variant - which is why palette swapping beats shipping
five copies of the same sprite sheet.

**Shockwave** - radial `SCREEN_UV` offset driven by a ring function of distance and time:

```glsl
uniform float progress : hint_range(0.0, 1.0) = 0.0;
uniform float amplitude : hint_range(0.0, 0.1) = 0.02;

void fragment() {
    vec2 centered = SCREEN_UV - vec2(0.5);
    float dist = length(centered);
    float ring = smoothstep(progress - 0.05, progress, dist) * (1.0 - smoothstep(progress, progress + 0.05, dist));
    vec2 offset = normalize(centered) * ring * amplitude;
    COLOR = vec4(texture(screen_texture, SCREEN_UV + offset).rgb, 1.0);
}
```

Screen read; strictly one at a time, and only when the budget allows a second pass.

---

## 7. Sharing materials and per-node variation

```glsl
// Same material for every enemy; each node gets its own flash amount.
instance uniform float flash_amount : hint_range(0.0, 1.0) = 0.0;
```

```gdscript
sprite.set_instance_shader_parameter("flash_amount", 1.0)
```

This keeps one material (one batch) while values vary per node. VERIFY instance-uniform support for 2D in
the installed 4.5 build; if unavailable, the fallback is duplicating the material for the few nodes that
need variation - and accepting the extra draw calls knowingly, recorded in the spec.

---

## 8. Checklist before handoff

- [ ] `shader_type canvas_item;` first; no Godot 3 constructs.
- [ ] Every uniform: correct hint + default; colors use `source_color`.
- [ ] Screen reads declare `hint_screen_texture` and the scene has the `BackBufferCopy`.
- [ ] No loops with dynamic bounds; texture reads counted and justified.
- [ ] Material shared; variation through instance uniforms where supported.
- [ ] Compiles on both shipped renderers.
- [ ] `shader_linter.py` clean; capture at max density shows no new breach.
