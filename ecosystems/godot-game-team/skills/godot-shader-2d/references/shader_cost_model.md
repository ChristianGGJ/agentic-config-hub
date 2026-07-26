# Shader Cost Model for 2D (Godot 4)

What actually costs GPU time in a canvas_item shader, in the order it matters, plus how to measure it and
how to degrade an effect per tier instead of cutting it.

---

## 1. The mental model

A fragment shader runs **once per covered pixel, per drawn layer**. A full-screen effect at 1080p is
~2,073,600 executions per frame. At 60 FPS that is 124 million executions per second. That is why "one
extra texture read" is not one extra read.

Cost drivers, ordered by real impact in 2D:

| # | Driver | Why it dominates |
|---|--------|------------------|
| 1 | **Overdraw** (stacked transparent layers) | Every layer re-runs the shader over the same pixels |
| 2 | **Screen reads** | Full-screen bandwidth per read, plus a back-buffer copy |
| 3 | **Texture reads per fragment** | Memory latency; dependent reads cannot be prefetched |
| 4 | **Loops** | Multiply everything inside them |
| 5 | **Divergent branches** | Both sides may execute for a warp/wavefront |
| 6 | **Transcendental math** (`sin`, `pow`, `exp`) | More expensive than mix/add/mul, but rarely the real cause |
| 7 | **Vertex work** | Trivial in 2D; a quad is 4 vertices |

Conclusion that saves the most time: **fix overdraw and screen reads first.** Micro-optimizing arithmetic
while a shader runs on five stacked full-screen quads is wasted effort.

---

## 2. Dependent texture reads

A read whose UV depends on the result of another read (distortion, refraction) cannot be prefetched and
stalls on memory:

```glsl
vec2 offset = texture(noise_texture, UV).rg;              // read 1
vec3 color  = texture(screen_texture, SCREEN_UV + offset).rgb;  // read 2 depends on read 1
```

Two dependent reads are the normal cost of distortion. Four are noticeable on integrated GPUs. The mitigation
is packing: put the mask, the noise, and the gradient into the R, G, and B channels of **one** texture and
read it once.

---

## 3. Branching

```glsl
// Divergent: neighboring pixels take different paths
if (mask > 0.5) { COLOR = a; } else { COLOR = b; }

// Branch-free, same result
COLOR = mix(b, a, step(0.5, mask));
```

Rules:

1. A branch on a **uniform** is usually free (the whole draw takes one path).
2. A branch on a **varying** (UV-derived, texture-derived) can execute both sides.
3. `mix`, `step`, `smoothstep`, `clamp` express most conditionals with no divergence and read better.
4. An early `discard` saves work but can disable optimizations; measure before adopting it.

---

## 4. Loops

```glsl
const int SAMPLES = 4;                    // unrollable: fine
for (int i = 0; i < SAMPLES; i++) { ... }

uniform int samples = 8;                  // NOT unrollable: BLOCKING (H8)
for (int i = 0; i < samples; i++) { ... }
```

A dynamic bound makes per-pixel cost unpredictable and prevents unrolling. If quality must be tunable, ship
two or three shader variants with different `const` values rather than one shader with a uniform bound.

---

## 5. Vertex vs fragment placement

Anything constant across the primitive belongs in `vertex()` - it runs 4 times per quad instead of once per
pixel:

```glsl
varying vec2 scrolled_uv;

void vertex() {
    scrolled_uv = UV + vec2(TIME * 0.1, 0.0);   // 4 executions
}

void fragment() {
    vec4 tex = texture(TEXTURE, scrolled_uv);   // ~2M executions, but no math here
}
```

The win scales with the covered area: negligible on a 16x16 sprite, real on a full-screen quad.

---

## 6. Overdraw control

| Technique | Effect |
|-----------|--------|
| Shrink the quad to the effect's real extent | Directly proportional saving |
| Tighter particle rectangles | Particle systems are the usual overdraw source |
| Fewer stacked transparent layers | Each layer is a full re-run |
| `unshaded` render mode where 2D light is not needed | Skips lighting math for every pixel |
| Merge two full-screen passes into one shader | Halves the bandwidth |

Diagnostic: shrink the window; if frame time drops sharply, the shader is fill-bound and overdraw is where
to look (see the profiling skill's CPU/GPU discrimination).

---

## 7. Measuring a shader's real cost

1. Capture a baseline with the effect **disabled** (set the material to null or the amount to 0).
2. Capture with the effect at **maximum on-screen density** - the worst intended case, not a demo.
3. Compare with the frame-budget analyzer; a GPU-bound difference shows as total frame time rising while
   script/physics categories stay flat.
4. Use the window-resize test to confirm the cost is per-pixel.
5. If available, the Visual Profiler attributes time to rendering passes; treat it as the authority for the
   GPU side.

A shader change without these two captures is not measurable, and per `context/definition-of-done.md` (row
C3) it does not ship.

---

## 8. Degrading instead of cutting

Per-tier quality beats removing the effect:

| Tier | Strategy |
|------|----------|
| T2 mainstream | Full effect |
| T1 low-end | Fewer samples (a lower-`const` variant), no screen read where a color overlay reads similarly, smaller affected area |
| Accessibility / user setting | A "reduce effects" toggle that swaps materials, respected by every effect |

Implementation: two materials, chosen at load from the settings, with the same uniform names so the calling
code does not care which one it drives. That symmetry is what makes tier degradation maintainable.

---

## 9. Checklist before handoff

- [ ] Overdraw checked: the effect's quad matches its real extent.
- [ ] Screen reads justified and counted against the 2-pass budget.
- [ ] Texture reads counted; channels packed where possible.
- [ ] No dynamic loop bounds; loops unrollable and small.
- [ ] Varying-dependent branches replaced with `mix`/`step` where practical.
- [ ] Primitive-constant math moved to `vertex()`.
- [ ] Two captures (effect off / effect at max density) attached, with the analyzer verdict.
- [ ] A degraded variant exists for T1 or the effect is proven affordable there.
