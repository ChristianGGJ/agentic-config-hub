## Export and CI Rules

Commands, version matching, caching, and the failure catalogue. VERIFY the version-specific flags against
the installed Godot 4.5 build (`context/godot-engine-facts.md`).

---

## 1. The commands

```bash
# Populate the .godot import cache on a clean checkout (VERIFY the flag exists in 4.5)
godot --headless --import

# Release export - the shipping artifact
godot --headless --export-release "Windows Desktop" build/windows/game.exe

# Debug export - keeps debug symbols and the remote debugger
godot --headless --export-debug "Windows Desktop" build/windows-debug/game_debug.exe

# Data-only pack (patching, DLC, mod distribution)
godot --headless --export-pack "Windows Desktop" build/game.pck

# In-engine tests, headless (VERIFY GUT flags)
godot --headless -s res://addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit
```

Facts:

- The preset name string must match `export_presets.cfg` **exactly**, spaces and slashes included.
- A missing export template exits nonzero - that is the signal CI exists to catch.
- The `.godot` cache must exist before an export, or resources fail to load. On a clean runner that means the
  import step is not optional.

---

## 2. Version matching

| Item | Must match |
|------|-----------|
| Engine binary | The project's target version (4.5) |
| Export templates | The engine version, exactly |
| .NET SDK | The target framework of the project (VERIFY) |
| GUT addon | Committed in the repository, so CI and developers run the same version |

Pin all of them in the workflow's `env:` block. A runner image update that silently changes a version is the
classic "it worked yesterday" CI failure, and pinning is the whole fix.

---

## 3. Caching

| Cache | Key | Why |
|-------|-----|-----|
| Export templates | Engine version | Large download, changes only with the engine |
| `.godot/` import cache | Engine version + asset hash | Big speedup; **stale cache = confusing import errors**, so the key must include the engine version |
| NuGet packages | Lockfile hash | Standard .NET caching |

Rule: any cache whose key does not include the engine version will eventually serve artifacts from a
different engine, and the resulting errors look like corruption rather than a cache problem.

---

## 4. C# interaction

- A C# compile error must fail the job **before** the export step; the export would otherwise use the last
  successful assembly and ship a build that does not contain the change.
- `dotnet test` runs the engine-free layer; GUT runs the in-engine layer. Both are required
  (`context/definition-of-done.md` row F).
- The export step needs the .NET SDK present, not just the runtime.
- Build configuration must match: exporting release while the assemblies were built debug produces a
  mismatch that only shows up at runtime.

---

## 5. Step ordering (and why)

```
1. checkout (lfs: true)      cheap, and everything depends on it
2. verify LFS payloads       catches pointer-text art in seconds, not after a 10-minute export
3. setup toolchain           .NET, engine, templates (cached)
4. --headless --import       the cache the export needs
5. static gates              seconds; fail before spending minutes
6. dotnet test               fast, engine-free
7. GUT headless              slower, in-engine
8. export                    the expensive step, only reached when everything above is green
9. verify artifact non-empty  a zero-byte artifact is a silent failure
10. upload artifact          so a human can launch it
```

The principle: **cheap and decisive checks first.** A pipeline that exports before linting wastes the most
expensive minutes on a change that a two-second scanner would have rejected.

---

## 6. Failure catalogue

| Symptom | Cause | Fix |
|---------|-------|-----|
| "Export template not found" | Engine/template version mismatch | Pin both; verify the install path |
| Artifact runs but art is missing/placeholder | Checkout without `lfs: true` (Q11) | Add the flag; keep the LFS verification step |
| Export succeeds, artifact is 0 bytes | Wrong `export_path`, or no write permission | Verify non-empty as a step (Q2/Q6) |
| Resources fail to load in the artifact | `.godot` cache not built before export | Run the import step |
| CI green with a broken test | GUT exit flag missing (Q12) | Add it; verify by breaking a test |
| "Cannot open file res://..." at runtime | Asset excluded by `exclude_filter`, or written to `res://` at runtime | Review filters; save under `user://` |
| Tests pass locally, fail in CI | Display-dependent test, or wall-clock dependency | Mark or fix (testing skill U5/U6) |
| Build works, C# change absent | Compile error tolerated before export | Fail the job on build errors |
| Import errors after an engine bump | Stale `.godot` cache from the cache key | Include the engine version in the key |

---

## 7. What ships and what does not

`exclude_filter` in the release preset excludes at minimum:

```
tests/*, *.md, profiling/*, addons/gut/*
```

Reasons: test fixtures can contain save files, the GUT addon is development tooling, profiling captures are
data nobody ships, and documentation belongs on the repository page. Every extra megabyte is download time
for a player.

Also verify what the pack **contains** at least once per release (the export log lists included files) -
"we thought that was excluded" is discovered late otherwise.

---

## 8. Checklist before handoff

- [ ] Engine, templates, .NET, and GUT versions pinned in the workflow.
- [ ] Checkout uses `lfs: true`, with a payload verification step.
- [ ] Import step runs before the export.
- [ ] Static gates and both test layers run before the export and can fail the job.
- [ ] Export uses `--headless`, writes under `build/`, and the artifact is verified non-empty.
- [ ] Artifact uploaded and launched by a human on a clean machine.
- [ ] `exclude_filter` keeps tests, fixtures, captures and dev addons out of the build.
- [ ] `export_preset_validator.py` (with `--workflow`) reports zero BLOCKING.
