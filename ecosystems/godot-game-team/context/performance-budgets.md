---
name: "performance-budgets-context"
version: "1.0.0"
description: "Hardware tiers, the per-frame millisecond budget breakdown, draw-call / VRAM / allocation ceilings, and the measurement protocol that makes them checkable."
type: "context"
---

> READ-ONLY GROUND TRUTH. These numbers are the contract that `frame_budget_analyzer.py` and the
> performance workflows check against. A change that breaches a ceiling is a defect regardless of
> how the game "feels".
>
> Marked **REVIEW**: the tiers and numbers are a professional default for a 2D game targeting
> 60 FPS on low-end hardware. The human confirms or edits them in the Wave 1 gate.

## Frame-rate targets

| Tier | Reference hardware | Target | Hard floor |
|------|--------------------|--------|-----------|
| **T1 low-end** (primary) | Integrated GPU laptop, 4-core CPU, 8 GB RAM, 1080p | 60 FPS sustained | never below 50 FPS for more than 2 consecutive frames |
| **T2 mainstream** | Discrete entry GPU, 6-core CPU, 16 GB RAM, 1080p | 60 FPS with headroom >= 30% | 60 FPS |
| **T3 handheld / low power** (REVIEW: in scope?) | Handheld PC or mobile-class GPU, 1280x720 | 60 FPS at reduced resolution | 45 FPS |

A frame at 60 FPS has **16.67 ms**. Every budget below is per frame on **T1**.

## Per-frame CPU budget (T1, 16.67 ms)

| Category | Budget | Measured with |
|----------|--------|---------------|
| Script logic (`_process`, idle, signals) | **4.0 ms** | Profiler "Script Functions" / `Performance.TIME_PROCESS` |
| Physics (`_physics_process`, collision, queries) | **3.0 ms** | Profiler "Physics" / `Performance.TIME_PHYSICS_PROCESS` |
| Render CPU (culling, command submission) | **4.0 ms** | Profiler frame breakdown |
| Audio + engine internals | **1.0 ms** | Profiler |
| **Reserve (spikes, GC, OS jitter)** | **4.67 ms** | remainder |

Rules:

1. A single system never exceeds **1.5 ms** in the script budget without an approved exception
   recorded in its spec.
2. `_physics_process` may run several times per rendered frame; the 3.0 ms budget is **per
   physics tick**, and a tick that exceeds it forces the engine to drop steps.
3. A **stutter** is any frame whose total time exceeds **2x** the target frame time (>= 33.3 ms).
   Zero stutters are allowed during a 60-second gameplay capture on T1.

## GPU and rendering ceilings (T1)

| Metric | Ceiling | Note |
|--------|---------|------|
| Draw calls per frame | **300** | 2D scene, gameplay view; atlases and shared materials are the lever |
| Distinct materials rendered per frame | **25** | Each unique shader/material combination breaks batching |
| Full-screen post-process passes | **2** | Each pass re-reads the screen texture |
| Active `Light2D` nodes affecting the viewport | **8** | 2D lights multiply batches and fill cost |
| VRAM for textures | **512 MB** | Includes atlases; compression policy in `render-pipeline-facts.md` |
| Viewport render scale | **1.0** on T1/T2 | Lowering scale is a T3 option, not a fix for overdraw |

## Memory and allocation ceilings

| Metric | Ceiling | Note |
|--------|---------|------|
| Live nodes in a gameplay scene | **1500** | `Performance.OBJECT_NODE_COUNT` |
| Node instantiations per frame during steady-state gameplay | **0** | Steady state means "no level load, no scene transition". Spawning goes through pools. |
| `queue_free()` calls per frame during steady-state gameplay | **0** | Same rule; pooled objects are deactivated, never freed |
| Managed allocations per frame in C# hot paths | **0 bytes** | No `new` in `_Process`/`_PhysicsProcess`; no LINQ, no closures, no boxing in hot paths |
| Static memory growth over a 10-minute session | **< 5%** | Growth beyond that is treated as a leak until proven otherwise |
| Save file size | **< 5 MB** per slot | See `save-format-spec.md` |

## Load-time budgets

| Event | Budget |
|-------|--------|
| Cold start to main menu | **< 3 s** on T1 |
| Level load (with loading screen) | **< 2 s** on T1 |
| Level load without a loading screen (streamed) | no frame above 33.3 ms |
| Save write | **< 100 ms**, off the main thread where possible |
| Save read | **< 250 ms** |

## Measurement protocol (how a claim becomes a fact)

1. Measurement happens in an **exported release build** on the target tier, never only in the
   editor. Editor numbers are indicative and are labeled as such.
2. A capture is **60 seconds of representative gameplay** (worst-case scene: maximum enemies,
   maximum VFX), with the same seed where the game is seeded.
3. Frame samples are exported as CSV/JSON with one row per frame and per-category milliseconds,
   then analyzed with `frame_budget_analyzer.py`.
4. Reported statistics: p50, p95, p99, worst frame, count of stutters, and per-category breach
   table. A change is judged on **p99 and stutter count**, not on the average.
5. A performance claim without a capture attached is not a fact and is rejected at review.
6. Before/after comparisons use the same build settings, same tier, same scene, same seed.

## Escalation thresholds

| Condition | Consequence |
|-----------|-------------|
| Any category over budget on T1 | The change does not ship; `performance-regression-hunt` opens |
| p99 frame time > 16.67 ms | Blocking defect |
| Any stutter (>= 33.3 ms) in the capture | Blocking defect |
| Draw calls > 300 | Blocking; fix is atlasing / material sharing, not lowering resolution |
| Steady-state instantiation or free count > 0 | Blocking; the system must move to a pool |

## VERIFY / REVIEW list

1. **REVIEW** every number above with the human: they encode the intended platform reality.
2. **REVIEW** whether T3 (handheld / mobile) is in scope - it changes the renderer choice.
3. **VERIFY** the exact `Performance` monitor names used by the capture script against the
   installed Godot 4.5 build.

## Change Policy

Read-only ground truth. Budgets change only through the 5-Phase Protocol with an approved manifest
naming this file; every change bumps the version. An agent never relaxes a budget to make its own
change pass - it escalates.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1); all numbers marked REVIEW. | cs-agentic-system-architect |
