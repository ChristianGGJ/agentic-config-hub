## Batching Rules for Godot 4 2D

Draw order, state changes, and the decisions that turn 125 sprites into 8 draw calls instead of 125.

---

## 1. Draw order is the algorithm

The renderer walks items in this order:

```
canvas_layer (ascending)
  -> z_index (ascending)
    -> tree order (top to bottom in the scene tree)
```

It merges **consecutive** commands that share state. "Consecutive" is why order matters more than
totals: 40 bullets drawn together are one call; 40 bullets alternating with 40 enemies are 80.

Consequence: you control draw calls with three levers, in this order of leverage:

1. **Atlas membership** - fewer distinct textures among items drawn together.
2. **Order** - group same-texture items contiguously inside each z band.
3. **Material sharing** - one instance reused, with instance uniforms for variation.

---

## 2. State that breaks a batch

| State | Notes |
|-------|-------|
| Texture | The dominant breaker; atlases exist for this |
| Material / shader | Two instances of the *same* shader still break: identity matters, not the code |
| Blend mode | `CanvasItemMaterial.blend_mode`; additive interleaved with mix costs one break each way |
| 2D light | Each light affecting an item adds passes (the estimator models this with `--light-passes`) |
| `clip_children` / `CanvasGroup` | Intermediate buffer; use only when a mask is genuinely required |
| `CanvasLayer` | Separate by design; the UI/gameplay split is intentional and its cost is accepted |
| `BackBufferCopy` | Forces a screen copy at that point in the order (screen-reading shaders) |

VERIFY the exact list for the selected renderer against the installed 4.5 build
(`context/render-pipeline-facts.md`); the *shape* of the rule is stable, the details are version facts.

---

## 3. Z bands: the cheapest fix available

```
z_index 0:  [enemy][enemy][prop][enemy][prop]      -> 5 breaks
z_index 0:  [enemy][enemy][enemy][prop][prop]      -> 2 breaks
```

Same pixels, same art, half the calls. Rule E3 of the estimator finds these bands. Practical ways to fix
order without changing the look:

- Give props and actors **different z_index values** inside the same visual layer (props -5, actors 0).
- Parent same-texture items under one node so tree order groups them.
- Keep spawned pooled instances under a single container per texture (bullets under `Projectiles`, sparks
  under `Sparks`).

---

## 4. Materials: identity, not code

```gdscript
# 40 draw calls: each node owns a material instance
for enemy in enemies:
    enemy.material = ShaderMaterial.new()
    enemy.material.shader = hit_flash_shader

# 1 draw call: one shared instance, per-node values through instance uniforms
for enemy in enemies:
    enemy.material = shared_hit_flash_material
    enemy.set_instance_shader_parameter("flash_amount", 0.0)
```

Where instance uniforms are unavailable, the honest options are: accept the extra calls for the few nodes
that need variation (recorded in the spec), or drive the effect from vertex colours / `modulate`, which
does not break the batch.

`modulate` is free: it is per-item data inside the same batch. Reach for it before a material.

---

## 5. Lights

A `Light2D` affecting N items adds passes for those items. The budget allows 8 active lights on T1
(`context/performance-budgets.md`). Cheaper alternatives that read almost the same in 2D:

| Instead of | Use |
|-----------|-----|
| A light per torch | One additive sprite per torch (no light pass, batches with other additive sprites) |
| Dynamic lighting for mood | A baked gradient in the art, or a full-screen colour grade (one pass) |
| Light for gameplay readability (highlight) | An outline shader on the highlighted item only |

Lights are for what genuinely needs to move and interact; ambience is art.

---

## 6. The measurement loop

```
inventory -> estimator (plan) -> author -> capture (truth) -> compare
```

1. The **estimator** works from a declared inventory: it is a planning instrument, right about the shape
   and approximate about the number.
2. The **capture** (profiling skill) is the authority: it counts real draw calls in a real build.
3. When they disagree, the inventory is wrong (a missing item, a material nobody declared) - which is
   itself useful information about the scene.
4. Re-estimate after every atlas or ordering change; it costs a second and catches regressions that a
   capture would only reveal later.

---

## 7. Anti-patterns

| Anti-pattern | Cost |
|--------------|------|
| One material instance per node | Linear draw calls in node count |
| Atlas per folder ("enemies", "props") | Breaks between co-drawn items; wasted atlas space |
| Additive effects at the same z as sprites | Two breaks per alternation |
| `clip_children` for a rounded corner | An intermediate buffer for a decoration |
| A light per decorative glow | Passes for ambience |
| Trusting the estimate as a result | The capture is the result; the estimate is the plan |
| Fixing draw calls by lowering resolution | Different bottleneck; hides the real cause |

---

## 8. Checklist before handoff

- [ ] Inventory reflects the **worst-case** frame, in draw order.
- [ ] Estimated draw calls within the ceiling; interleaving (E3) resolved.
- [ ] Distinct materials within budget; variation via instance uniforms or `modulate`.
- [ ] Lit items within budget; ambience moved to art where possible.
- [ ] Atlas membership follows co-occurrence, pages within max texture size.
- [ ] A real capture confirms the estimate before the claim is made.
