# Capture Protocol: turning a measurement into evidence

A capture is evidence only if someone else can reproduce it. This reference is the operational procedure:
what to build, what to play, how long, what to record alongside the numbers, and what silently invalidates
a comparison.

---

## 1. Build requirements

| Requirement | Why |
|-------------|-----|
| **Exported release build** | The editor adds debug collision shapes, remote-debugger traffic, and different resource paths |
| Same export preset as shipping | Optimization and stripping settings change timings |
| Target-tier hardware (T1 unless stated) | A capture on the developer's machine proves nothing about the minimum spec |
| Vsync setting recorded | Vsync caps frame time and hides headroom; a capture with vsync on cannot show p99 above the refresh interval |
| Resolution and window mode recorded | Fill-rate cost scales with pixels |
| No debug overlays running | The overlay itself costs script time and draw calls |

If a capture must be taken in the editor (quick triage), the report says so explicitly and the number is
never used as a verdict.

---

## 2. Scene selection: worst case, not typical case

Budgets are defended at the worst intended moment, not the average one:

- Maximum simultaneous enemies the design allows.
- Maximum VFX density (the biggest explosion, the heaviest weapon).
- The most expensive level or arena.
- Any known heavy moment (wave spawn, boss phase change, screen-wide clear).

A capture of a quiet corridor is not evidence about the game. If the design has no defined worst case,
that is a planning gap to escalate, not a reason to capture something easier.

---

## 3. Determinism

| Variable | How to fix it |
|----------|---------------|
| Randomness | Seed every RNG from a fixed value for the capture; record the seed |
| Input | Use a scripted input sequence or a replay where available; otherwise repeat the same routine and note it |
| Time of day / background load | Close other applications; note anything unavoidable |
| Save state | Start from a fixed save fixture, never "wherever I was" |
| Enemy AI tick phase | Staggered phases are fine, but the seed must fix them |

Without determinism the capture is still useful as an absolute verdict (does it breach the budget?), but
it cannot support a before/after comparison, and the report must state that.

---

## 4. Duration and warm-up

- **Warm-up:** discard the first ~1 second after load. It contains shader compilation, first-use resource
  loads, and one-time allocations that are load-budget concerns, not frame-budget concerns.
- **Duration:** 60 seconds. Long enough for p99 to mean something (about 3600 frames at 60 FPS), short
  enough to repeat often.
- Shorter captures (10-15 s) are acceptable for triage loops but never for a verdict, because p99 over 600
  frames is 6 frames - too few to be stable.

---

## 5. What to record alongside the numbers

Every capture is filed with a short header (in the work item, or a sidecar `.md`):

```
capture: GDT-PRF-014-after.csv
build:   release, preset "Windows Desktop", commit a1b2c3d
tier:    T1 (integrated GPU laptop, 1080p, vsync off)
scene:   arena_02, 24 enemies, seed 12345
routine: scripted input replay "stress_a", 60 s, first 1 s discarded
notes:   background: none
```

Without this header the capture is a file of numbers nobody can defend six weeks later.

---

## 6. What invalidates a comparison

Any difference between baseline and current other than the change itself:

- Different scene, enemy count, or seed.
- Different build configuration (debug vs release, different preset).
- Different hardware or a different vsync/resolution setting.
- Different duration (percentile ranks stop being comparable).
- More than one code change between the two captures.
- The baseline was taken in the editor and the current one in an exported build.

When a comparison is invalidated mid-work, the correct action is to re-take the baseline, not to reason
about the delta anyway.

---

## 7. Storage and lifetime

| Item | Where | Kept until |
|------|-------|-----------|
| Capture CSV/JSON | `profiling/<work-item-id>-<before|after>.csv` | The work item ships and the release is tagged |
| Analyzer JSON output | Attached to the work item | Same |
| Baselines for a milestone | `profiling/baselines/<milestone>/` | The milestone closes |

Captures are text and diff well; they are committed unless they are large, in which case only the analyzer
JSON summary is committed and the raw file is archived.

---

## 8. Running the analysis

```bash
# Absolute verdict
python frame_budget_analyzer.py profiling/GDT-PRF-014-after.csv \
    --target-fps 60 --budget "script=4.0,physics=3.0,render_cpu=4.0,other=1.0" \
    --max-draw-calls 300 --label GDT-PRF-014

# Before/after with a regression check
python frame_budget_analyzer.py profiling/GDT-PRF-014-after.csv \
    --baseline profiling/GDT-PRF-014-before.csv --label GDT-PRF-014

# CI-friendly, fails the job on DEGRADED too
python frame_budget_analyzer.py capture.csv --fail-on degraded --json
```

---

## 9. Checklist before attaching a capture to a work item

- [ ] Exported release build on the target tier; settings recorded.
- [ ] Worst-case scene, fixed seed, fixed routine, all recorded.
- [ ] Warm-up discarded; 60 seconds captured.
- [ ] Analyzer verdict included (text or JSON), not a hand-read conclusion.
- [ ] For a comparison: baseline differs from current in exactly one change.
- [ ] Header block filed with the capture so it is reproducible later.
