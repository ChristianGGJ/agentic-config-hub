# Reading the Godot 4 Profiler and Monitors

What each number means, how to tell CPU-bound from GPU-bound, the triage decision tree, and the
misreadings that send teams optimizing the wrong thing.

---

## 1. The three surfaces

| Surface | Shows | Use for |
|---------|-------|---------|
| **Profiler** (Debug panel) | Per-frame time split into Physics / Process / Physics Process / Idle, plus per-function script timings | Finding *which function* costs time |
| **Monitors** tab | Time-series of engine counters (FPS, memory, draw calls, node count, VRAM) | Trends over a session: leaks, creeping draw calls |
| **Visual Profiler** | GPU-side timings per rendering pass | Deciding whether the GPU is the bottleneck |

The exported-build capture (`frame_capture.gd`) reads the same counters the Monitors tab shows, which is
what makes the two comparable. The editor Profiler has no exported-build equivalent, so its numbers are
diagnostic, never the shipped verdict.

---

## 2. Self time vs total time

In the script-functions list:

- **Total time** includes everything the function called.
- **Self time** is the function's own work.

Optimize by **self time**. A parent with 8 ms total and 0.2 ms self time is not the problem; one of its
children is. The classic waste of a day: rewriting the orchestrating function.

---

## 3. CPU-bound or GPU-bound?

| Observation | Reading |
|-------------|---------|
| Process + Physics + Idle roughly equal the frame time | **CPU-bound**; attack the biggest category |
| CPU categories sum well below the frame time, yet frame time is high | **GPU-bound**; look at fill rate, overdraw, shader cost, full-screen passes |
| Frame time drops sharply when the window is made tiny | **Fill-rate bound** (per-pixel cost dominates) |
| Frame time unchanged when the window shrinks | Not fill-rate; vertex/draw-call or CPU bound |
| Draw calls high and frame time high together | **Draw-call bound**; batching is the lever |
| Frame time high only while many entities are on screen, draw calls stable | Script or physics per-entity cost |

The window-resize test is the fastest CPU/GPU discriminator available and costs nothing.

---

## 4. Triage decision tree

```
Frame over budget?
+-- Spikes at irregular intervals, script category?
|     -> allocation churn / GC. Run instantiation_churn_scanner.py. Pool.
+-- Script category high and FLAT?
|     -> too much per-frame logic. Check self time; cache lookups; throttle AI tick rate.
+-- Physics category high?
|     +-- Many bodies/areas?      -> reduce count, sleep distant bodies, coarser shapes
|     +-- Many queries/raycasts?  -> cache results, lower query rate, use layers to cut candidates
|     `-- Complex shapes?         -> convex/simple shapes; avoid concave polygons in motion
+-- Draw calls near/over ceiling?
|     -> batch breakers: atlas the textures, share materials, group by z_index
+-- GPU-bound (see table above)?
|     +-- Full-screen passes > 2? -> merge or drop passes
|     +-- Heavy fragment shader?  -> shader_linter.py; move math to vertex; cut dependent reads
|     `-- Overdraw?               -> fewer stacked transparent layers, smaller particle quads
`-- Node count climbing?
      -> leak or missing release; pooling skill
```

Each leaf names a different skill. That is deliberate: this skill decides *where* the cost is, and hands
the fix to the owner.

---

## 5. Physics timing subtleties

- `_physics_process` runs at a fixed rate (60/s by default) and may run **0, 1, or several times** per
  rendered frame. A physics tick over budget forces the engine to drop steps, which reads as inconsistent
  movement rather than a low FPS number.
- The physics budget (3.0 ms) is **per tick**, not per rendered frame.
- `max_physics_steps_per_frame` (default 8) caps catch-up; hitting it means physics can no longer keep
  real time - the game slows down.
- Collision **layers and masks** are the cheapest optimization in the physics category: a body that cannot
  collide with anything on its mask is never tested against it.

---

## 6. Common misreadings

| Misreading | Reality |
|------------|---------|
| "FPS is 60, we are fine" | FPS is an average over a second; one 40 ms frame inside it is a stutter the player feels |
| "The editor says 200 FPS" | The editor runs with different settings, a different renderer state, and debug collision shapes |
| "Memory grows, we have a leak" | It may be normal warm-up: judge growth over 10 minutes in steady state, not the first 30 seconds |
| "Draw calls dropped, so we are faster" | If the game was CPU-script-bound, fewer draw calls change nothing measurable |
| "This function is 8 ms in the profiler" | Check self time; the cost may be in a child |
| "Physics is fine, it is 2 ms" | Per rendered frame it may be 2 ms because ticks were dropped; look at ticks per frame |
| "The spike is random" | Spikes are rarely random: pooled scene ran dry, a resource loaded, a GC ran, a save wrote |

---

## 7. Instrumenting for repeatability

To make captures comparable, fix the variables:

1. Same build (same export preset, same optimization settings).
2. Same scene, same enemy count, same VFX density.
3. Same seed for anything random.
4. A **warm-up** period excluded from the capture (the first second after load contains shader
   compilation and one-time allocations).
5. No background applications competing for CPU/GPU (recorded in the report if unavoidable).
6. Same duration - 60 seconds - so percentile ranks are computed over comparable sample counts.

The capture protocol reference covers this in operational detail; the point here is that a comparison
between two captures is only as valid as the sameness of everything except the change.

---

## 8. Checklist before drawing a conclusion

- [ ] Capture is from an exported build on the target tier.
- [ ] Warm-up excluded; 60 seconds of worst-case gameplay recorded.
- [ ] Verdict computed with `frame_budget_analyzer.py`, not read by eye.
- [ ] CPU/GPU discriminated (window-resize test or Visual Profiler) before naming a cause.
- [ ] Optimization target chosen by **self time**, not total time.
- [ ] One hypothesis per measurement; one change per comparison.
- [ ] Conclusion names the responsible subsystem and the skill that owns the fix.
