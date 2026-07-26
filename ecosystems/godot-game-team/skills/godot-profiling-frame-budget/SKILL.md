---
name: "godot-profiling-frame-budget"
description: "Use when a Godot 4 game drops frames or stutters and the cause must be found before fixing anything: reading the Godot profiler and monitors, capturing frame samples in an exported build, checking a capture against the per-category frame budget, proving a performance change improved p99 and stutter count, or triaging whether the bottleneck is script, physics, draw calls, or GPU fill."
---

# Profiling and Frame Budget for Godot 4

## Overview

Performance work without measurement is superstition. This skill owns **measurement and verdicts**: how
to capture, what the numbers mean, which bottleneck they point to, and whether a change actually helped.
The fixes live elsewhere (pooling for churn, threading for offload, batching for draw calls).

Two rules govern everything here:

1. **Judge on p99 and stutter count, never on the average.** A 60-FPS average with one 40 ms frame per
   second is a game that feels broken; the average hides exactly what the player feels.
2. **A performance claim without a capture attached is not a fact.** It is rejected at review
   (`context/definition-of-done.md`, row B1).

## The budget (from `context/performance-budgets.md`)

At 60 FPS a frame is **16.67 ms**, split on the T1 reference machine:

| Category | Budget | What lands here |
|----------|--------|-----------------|
| Script logic | 4.0 ms | `_process`, idle work, signal handlers |
| Physics | 3.0 ms | `_physics_process`, collisions, queries (per tick) |
| Render CPU | 4.0 ms | Culling, command submission |
| Audio + engine | 1.0 ms | Mixing, internals |
| Reserve | 4.67 ms | Spikes, GC, OS jitter |

A **stutter** is any frame >= 33.3 ms (2x budget). Zero stutters are allowed in a 60-second T1 capture.

## Workflow 1: capture and judge

**Goal:** an evidence-backed verdict on the current build.

1. **Phase 1 (read-only)** - read `context/performance-budgets.md` (tiers, ceilings, protocol).
2. Export a **release** build for the target tier. Editor numbers are indicative only and are labeled as
   such in the report.
3. Record 60 seconds of **worst-case representative** gameplay (maximum enemies, maximum VFX, fixed seed
   where the game is seeded) with `assets/frame_capture.gd`.
4. Analyze:

   ```bash
   python scripts/frame_budget_analyzer.py user://profiling/capture.csv \
       --target-fps 60 --budget "script=4.0,physics=3.0,render_cpu=4.0,other=1.0" \
       --max-draw-calls 300 --label GDT-PRF-001
   ```

5. Read the verdict: **PASS** / **DEGRADED** (headroom under 10%) / **FAIL** (any stutter, p99 over
   budget, a category p99 over budget, or draw calls over ceiling).
6. **Verify:** the report is attached to the work item; the capture file is kept as evidence.

## Workflow 2: triage which subsystem is guilty

**Goal:** point at a cause before changing code.

Use the analyzer's per-category table plus the in-editor profiler, in this order:

| Evidence | Likely bottleneck | Next tool |
|----------|-------------------|-----------|
| `script_ms` p99 spikes at irregular intervals | Allocation churn / GC | `instantiation_churn_scanner.py` (pooling skill) |
| `script_ms` high and flat | Too much per-frame logic, or per-frame lookups | Profiler "Script Functions" self-time; cache lookups, throttle AI |
| `physics_ms` high | Too many bodies/areas, or expensive queries | Reduce shapes, tune layers/masks, throttle raycasts |
| Draw calls near/over ceiling | Batch breakers | `draw_call_estimator.py` (batching skill) |
| GPU-bound (frame time flat, CPU categories low) | Fill rate / overdraw / heavy shaders | `shader_linter.py` + the viewport skill (fewer full-screen passes) |
| Node count climbing | Leak or missing release | Pooling skill; check `nodes` column trend |
| Only the first seconds are bad | Load-time work leaking into gameplay | Move to the loading screen; prewarm pools |

Rule: **one hypothesis, one measurement.** Changing three things and re-capturing once teaches nothing.

## Workflow 3: prove a change helped

**Goal:** a defensible before/after.

1. Capture the **baseline** before touching code (same build settings, tier, scene, seed).
2. Make exactly one change.
3. Capture again and compare:

   ```bash
   python scripts/frame_budget_analyzer.py after.csv --baseline before.csv --label GDT-PRF-014
   ```

4. Read `outcome`: **IMPROVED** requires p99 down by >= 0.1 ms and stutters not up. `REGRESSED` blocks
   the change.
5. Check the full category table for a **traded** breach - a change that halves script time by moving
   work into physics is not an improvement.
6. **Verify:** gameplay tests still green (an optimization is not a redesign), and the comparison output
   is attached to the work item.

## What the monitors mean

| Monitor | Reads as | Caveat |
|---------|----------|--------|
| `TIME_FPS` | Frames per second | An average; useless alone |
| `TIME_PROCESS` | Seconds in idle/script last frame | Includes signal handlers |
| `TIME_PHYSICS_PROCESS` | Seconds in physics last frame | Per tick, and a tick may run several times per frame |
| `RENDER_TOTAL_DRAW_CALLS_IN_FRAME` | Draw calls | **VERIFY** the constant name for 4.5 |
| `RENDER_TOTAL_OBJECTS_IN_FRAME` | Objects submitted | **VERIFY** |
| `MEMORY_STATIC` | Static memory in use | Growth > 5% over 10 min = suspected leak |
| `OBJECT_NODE_COUNT` | Live nodes | Must be flat in steady state |

The in-editor Profiler and Monitors tab remain the authority when they disagree with a computed split;
the capture script's render/other split is an approximation and says so.

## Tools

| Tool | Purpose |
|------|---------|
| `scripts/frame_budget_analyzer.py` | Percentiles (p50/p95/p99/max), per-category breach table, stutter list, draw-call and node ranges, verdict, and an optional `--baseline` comparison; `--json` for CI |

```bash
python scripts/frame_budget_analyzer.py --help
python scripts/frame_budget_analyzer.py assets/sample_capture.csv --json | python -m json.tool > /dev/null
python scripts/frame_budget_analyzer.py after.csv --baseline before.csv --fail-on degraded
```

## References

| File | Contents |
|------|----------|
| `references/profiler_reading.md` | Each profiler panel and monitor, self-time vs total time, the triage decision tree, CPU-bound vs GPU-bound discrimination, common misreadings |
| `references/capture_protocol.md` | How to produce a capture that is evidence: build settings, scene selection, seeding, duration, warm-up, what invalidates a comparison, how to store captures |

## Assets

| File | Use |
|------|-----|
| `assets/frame_capture.gd` | In-game recorder that writes the analyzer's CSV format from the Performance monitors |
| `assets/sample_capture.csv` | Canonical capture format (60 frames, one intentional stutter - it FAILs on purpose to show the report) |
| `assets/sample_capture_baseline.csv` | A worse capture of the same scene, for demonstrating `--baseline` comparisons |

## Anti-patterns this skill refuses to produce

- A performance claim with no capture attached.
- Judging a change on average FPS or on "it feels smoother".
- Measuring in the editor and reporting it as the shipped result.
- Comparing captures taken on different scenes, tiers, seeds, or build configurations.
- Changing several things between two captures.
- Accepting a fix that improves one category by breaching another.
- Raising a budget number so a change passes (budgets change through the context pack, at a gate).

## Success criteria

1. Every performance work item carries a capture and an analyzer verdict.
2. Verdict is **PASS** for the shipping build on T1: zero stutters, p99 within 16.67 ms, no category p99
   over budget, draw calls within ceiling.
3. Every optimization shows `outcome: IMPROVED` against its own baseline, with no traded breach.
4. `MEMORY_STATIC` and `OBJECT_NODE_COUNT` are flat across a 10-minute session.
