## Viewport Composition in Godot 4 2D

SubViewport mechanics, update modes, stretch, input routing, and what each pass actually costs.

---

## 1. The composition shapes

| Shape | Structure | Use |
|-------|-----------|-----|
| **Direct** | Everything draws to the root viewport | Simplest; no low-res scaling, no full-screen effect |
| **Low-res world** | `SubViewportContainer` -> `SubViewport(base_res)` -> world | Pixel-perfect scaling; the default for pixel art |
| **World + post-fx** | Low-res world, then `BackBufferCopy` + a full-screen `ColorRect` on a higher `CanvasLayer` | One or two global effects |
| **Secondary view** | A second `SubViewport` with its own camera, displayed by a container or a `ViewportTexture` | Minimap, portrait, security camera |
| **Render to texture** | `SubViewport` consumed as a `ViewportTexture` by a sprite or a shader | In-world screens, mirrors, previews |

Rule of thumb: **one** low-res world viewport, **at most two** full-screen passes, and secondary
viewports sized to their display area.

---

## 2. Update modes are the cost dial

| Mode | Renders | Use for |
|------|---------|---------|
| `always` | Every frame | The main world view only |
| `when_visible` | Only while its container is visible | Minimaps, portraits, anything toggled |
| `when_parent_visible` | Follows the parent's visibility | Nested UI views |
| `once` | One frame, then stops | Static previews (equipment doll after a change) |
| `disabled` | Never, until updated manually | Event-driven views: set `render_target_update_mode` when the data changes |

A secondary viewport left on `always` is a second full render of whatever it contains, every frame,
forever - and it never shows up as a "feature", only as missing budget. Rule W4 exists for it.

---

## 3. Stretch, scale, and pixel-perfection

For a base resolution B and a window W:

| Situation | Result |
|-----------|--------|
| W = B * N (integer, uniform) | Each source pixel becomes an N x N block: crisp |
| W = B * 1.5 | Some pixels become 2 wide, others 1: visible unevenness |
| W not proportional to B | Non-uniform stretch: distortion on one axis |

Practical setup for pixel art:

1. `SubViewport` at the base resolution, texture filter Nearest.
2. `SubViewportContainer` with stretch enabled.
3. Project stretch mode `canvas_items` or `viewport` plus integer scale mode, and 2D transform snapping
   (VERIFY the exact setting names for the installed 4.5 build).
4. Letterboxing rather than a fractional scale when the window aspect does not match.

The validator's rule W8 computes the scale from the declared `base_resolution` and `window_size` and warns
on anything non-integer or non-uniform.

---

## 4. Cameras and culling

- A `SubViewport` renders what its own camera sees; a viewport with **no camera and no children renders
  nothing** (rule W10) - a surprisingly common cause of "my minimap is black".
- Two views of the same world need two cameras, and usually two culling masks: the minimap camera renders
  only the minimap layer, the world camera excludes it.
- `Camera2D.limit_*` and smoothing belong to the camera, not the viewport; a shaky minimap is usually a
  camera setting, not a composition problem.

---

## 5. Input routing (the trap)

- A `SubViewportContainer` forwards input into its viewport by default; a `SubViewport` used purely as a
  texture does not receive input at all.
- UI inside a low-res viewport receives coordinates in **viewport** space, not window space - a click at
  window (1200, 640) arrives at (600, 320) in a 2x-scaled 640x360 viewport.
- A full-screen post-process `ColorRect` on a top `CanvasLayer` will swallow mouse input unless its
  `mouse_filter` is set to ignore. That is the most common "the UI stopped responding after I added the
  CRT effect" report.

---

## 6. Cost model

Per full-screen pass, per frame, at window resolution:

| Item | Cost |
|------|------|
| Screen copy (`BackBufferCopy`) | One full-screen write |
| Pass read | One full-screen read (plus any extra texture reads in the shader) |
| Pass write | One full-screen write |

So two passes cost roughly four full-screen touches plus the copies. At 1080p that is ~8 million pixel
operations per frame before the shader does anything interesting - which is why the budget is two and why
merging two effects into one shader is the standard optimization.

A low-res world viewport **reduces** cost: the world renders at 640x360 (230k pixels) and only the final
upscale touches 1080p.

---

## 7. Merging two passes into one

```glsl
// Two passes: read screen, apply CRT, write; read screen, apply grade, write.
// One pass: read screen once, apply grade then CRT, write once.
void fragment() {
    vec3 c = texture(screen_texture, SCREEN_UV).rgb;
    c = apply_grade(c);      // was pass 2
    c = apply_crt(c, SCREEN_UV);  // was pass 1
    COLOR = vec4(c, 1.0);
}
```

Merging is almost always possible when both passes are pure colour transforms. It is not possible when
one pass needs the *result* of the other's spatial blur (bloom): those genuinely need two passes, which is
why bloom usually spends the whole budget.

---

## 8. Checklist before handoff

- [ ] Chain spec declared and `viewport_chain_validator.py` PASS.
- [ ] One `always` viewport (the world); everything else `when_visible` / `once` / manual.
- [ ] Window scale integer and uniform; Nearest filtering; snapping enabled.
- [ ] Every screen-reading pass has an earlier `BackBufferCopy`.
- [ ] Full-screen `ColorRect` passes set `mouse_filter` to ignore.
- [ ] Secondary viewports sized to their display area, with their own camera and culling mask.
- [ ] Passes <= 2, and a capture confirms the bandwidth cost is inside budget.
