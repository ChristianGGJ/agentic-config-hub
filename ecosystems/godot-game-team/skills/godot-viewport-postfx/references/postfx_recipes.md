## Post-Processing Recipes for Godot 4 2D

Each recipe states what it costs in passes, whether it needs a screen read, and how to fit it inside a
two-pass budget.

---

## Budget accounting

| Effect | Passes | Screen read | Mergeable with a colour pass |
|--------|--------|-------------|------------------------------|
| Colour grading / LUT | 1 | yes | yes |
| CRT (scanlines, vignette, tint) | 1 | yes | yes |
| Chromatic aberration | 1 | yes | yes |
| Vignette alone | 0 (a sprite overlay) | no | n/a |
| Screen distortion (water, heat) | 1 | yes | yes, if the distortion is last |
| Shockwave | 1 | yes | yes |
| Bloom (threshold + blur + composite) | 2 | yes | **no** - the blur needs its own target |
| Screen transition (dissolve, wipe) | 0-1 | usually no | n/a - it is a fullscreen sprite with alpha |
| Palette reduction / dithering | 1 | yes | yes |
| Motion blur | 2+ | yes | no (needs history) |

The rule that follows: **bloom or motion blur consumes the whole budget.** If the game wants bloom plus a
CRT look, the CRT must merge into the bloom composite pass, or one of them is cut. That decision belongs
in the plan, not in an ad-hoc third pass.

---

## 1. Colour grading (cheapest global look change)

```glsl
uniform sampler2D screen_texture : hint_screen_texture, repeat_disable, filter_linear;
uniform vec4 lift : source_color = vec4(0.0, 0.0, 0.02, 1.0);
uniform vec4 gain : source_color = vec4(1.05, 1.0, 0.95, 1.0);
uniform float saturation : hint_range(0.0, 2.0) = 1.0;

void fragment() {
    vec3 c = texture(screen_texture, SCREEN_UV).rgb;
    c = c * gain.rgb + lift.rgb;
    float luma = dot(c, vec3(0.2126, 0.7152, 0.0722));
    COLOR = vec4(mix(vec3(luma), c, saturation), 1.0);
}
```

One read, no branches. This is the pass everything else merges into.

---

## 2. CRT

See `assets/crt.gdshader`: scanlines from a sine over `SCREEN_UV.y`, vignette from squared distance to
centre, a phosphor tint, and a global `amount` for the accessibility toggle. No extra texture reads, so it
merges into a grading pass by concatenating the two colour transforms.

Tuning notes: scanline count is tied to the *window* height, not the base resolution, or the lines swim
when the window resizes. Above ~0.3 strength the image loses more light than the effect is worth.

---

## 3. Bloom (the expensive one)

```
pass 1: read screen -> threshold bright pixels -> blur (downsampled target)
pass 2: read screen + read blurred target -> add -> write
```

Cost controls:

1. Blur at **quarter resolution**; nobody sees the difference in a bloom.
2. A separable blur (horizontal then vertical) is cheaper than a box, but that is two more passes - at
   quarter res it is usually still cheaper than a wide single-pass kernel.
3. Threshold high (0.8+) so only genuine highlights bloom; low thresholds make the whole screen mushy and
   cost the same.
4. If the game is pixel art, consider **not** blooming: a hand-authored glow sprite costs zero passes and
   looks more deliberate.

---

## 4. Screen distortion (water, heat, shockwave)

Uses the water/shockwave shaders from the shader skill. Composition rules:

- The distortion pass must be **after** everything it should distort, and before grading (distorting a
  graded image is fine; grading a distorted one is also fine - pick one and keep it).
- A localized distortion (a heat patch over a lava tile) does **not** need a full-screen pass: a sprite
  with the distortion shader plus a `BackBufferCopy` sized to that area is enough, and it costs a fraction
  of the bandwidth.
- Many small screen-reading sprites are worse than one full-screen pass: each `BackBufferCopy` is a copy.
  Two or three localized patches are fine; twenty are not.

---

## 5. Screen transitions

A transition is not post-processing: it is a full-screen sprite with an alpha mask, animated by a shader
parameter or an `AnimationPlayer`.

```glsl
// wipe.gdshader - no screen read at all
uniform sampler2D mask : filter_linear;
uniform float progress : hint_range(0.0, 1.0) = 0.0;

void fragment() {
    float m = texture(mask, UV).r;
    COLOR = vec4(vec3(0.0), step(m, progress));
}
```

Zero passes against the budget, and it composes with anything. Reach for this before a screen-reading
transition.

---

## 6. Accessibility and tiering

Every post-process pass ships with:

1. An `amount` uniform (0 disables the effect without unloading the material).
2. A settings entry that drives it, respected on load.
3. A recorded decision for T1: full, reduced, or off.

Effects that flash, shake, or pulse need this by default - `context/definition-of-done.md` row C7 requires
graceful degradation, and a player who needs it off should not have to edit a config file.

---

## 7. Debugging a chain

| Symptom | Cause | Check |
|---------|-------|-------|
| Pass renders nothing | Missing `BackBufferCopy` earlier in order (W6) | The chain spec and the validator |
| Pass renders the previous frame | Copy happens after the pass in draw order | Order values |
| UI stopped responding | Full-screen `ColorRect` swallowing input | `mouse_filter = ignore` |
| Effect visible in the editor, not in game | Different `CanvasLayer` order at runtime | Explicit `layer` and `order` |
| Pixel art shimmers when the camera moves | Non-integer scale or missing snapping (W8) | Base vs window size |
| Frame time jumped after adding a pass | Bandwidth: two passes + copies | A capture, then merge the passes |
| Minimap is black | Viewport with no camera or no content (W10) | The chain spec |

---

## 8. Checklist before handoff

- [ ] Pass count within budget after the change; each pass justified in the spec.
- [ ] Screen reads backed by a `BackBufferCopy` with a lower order.
- [ ] Localized distortions use a sized copy, not a full-screen pass.
- [ ] Transitions implemented as sprites, not screen reads.
- [ ] Every effect has an `amount` uniform and a settings entry.
- [ ] `viewport_chain_validator.py` PASS and `shader_linter.py` clean.
- [ ] A capture before and after shows the bandwidth cost inside budget.
