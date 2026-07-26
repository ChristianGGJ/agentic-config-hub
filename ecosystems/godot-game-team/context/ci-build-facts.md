---
name: "ci-build-facts-context"
version: "1.1.0"
description: "Build and CI ground truth: export templates, headless export commands, test runners, Git and LFS rules, GitHub Actions facts, and secret handling."
type: "context"
---

> READ-ONLY GROUND TRUTH for turning the repository into shippable builds. Facts marked **VERIFY**
> must be confirmed against the installed Godot 4.5 build and the actual CI provider before Wave 5.

## Toolchain

| Item | Fact |
|------|------|
| Engine binary | Godot 4.5 **.NET build** (C# support). The non-.NET build cannot run this project. |
| Export templates | Must match the engine version **exactly**. A 4.5 project cannot export with 4.4 templates. |
| .NET SDK | Required on any machine that builds or exports the project (**VERIFY** the target framework) |
| Editor-less mode | `--headless` runs without a window; required on CI runners |
| Asset import | The `.godot/` cache must exist before an export. On a clean checkout the import step runs first (`godot --headless --import`) - **VERIFY** flag availability in 4.5 |

## Export commands

**Platform scope (approved 2026-07-25): Windows only.** Linux, macOS, and Web are out of scope;
adding one is an architecture decision that reopens the renderer, threading, and secret-handling
facts.

```bash
# Import assets on a clean checkout (populates .godot/)
godot --headless --import

# Release export (the only shipping artifact)
godot --headless --export-release "Windows Desktop" build/windows/game.exe

# Debug export (keeps debug symbols and the remote debugger)
godot --headless --export-debug "Windows Desktop" build/windows/game_debug.exe

# Data-only pack
godot --headless --export-pack "Windows Desktop" build/game.pck
```

Facts:

- The preset name string must match `export_presets.cfg` exactly, including spaces and slashes.
- A missing export template fails the export with a nonzero exit code - that is the CI signal.
- Exactly two presets exist: `Windows Desktop` release and `Windows Desktop` debug.
  `export_preset_validator.py` fails if a third preset appears without a manifest row.

## `export_presets.cfg`

| Fact | Detail |
|------|--------|
| Location | Project root; it is a text INI-like file |
| Content | One `[preset.N]` block plus a `[preset.N.options]` block per preset |
| Sensitive fields | Keystore paths/passwords, notarization credentials, and script encryption keys can appear here |
| Rule | The file is **versioned**, but **never** with a secret value in it. Secrets come from environment variables at build time (**VERIFY** the supported env-var names for the installed version) |
| Rule | Every shipping platform has exactly one release preset, named in `ci-build-facts` and validated by `export_preset_validator.py` |
| Rule | A release preset never has debug flags enabled; a debug preset never writes to the release artifact path |

## Test runners

| Layer | Runner | Invocation |
|-------|--------|-----------|
| In-engine node behavior (GDScript) | **GUT** (`addons/gut/`) | `godot --headless -s res://addons/gut/gut_cmdln.gd -gdir=res://tests/integration -ginclude_subdirs -gexit` (**VERIFY** flags for the installed GUT version) |
| Engine-free logic (C#) | `dotnet test` or gdUnit4 (**REVIEW** which is adopted) | `dotnet test` over the test project |
| Static gates | The ecosystem's Python linters | `python skills/<skill>/scripts/<tool>.py --json` |

Facts:

- A test run that needs a display fails on a headless runner unless it is `--headless`-safe. Tests
  that require rendering are marked and excluded from the default CI job.
- GUT exits nonzero on failure only when the exit flag is passed; without it CI reports green on
  failing tests. **VERIFY** the exact flag and assert it in the workflow.
- Test determinism: fixed seeds, fixed physics tick, no wall-clock dependence, no `randf()` without
  a seeded generator.

## Git rules

**Never committed** (`.gitignore`):

```
.godot/
bin/
obj/
.mono/
build/
export/
*.tmp
```

**Text and diffable** (never LFS): `.tscn`, `.tres`, `.gd`, `.cs`, `.gdshader`, `.cfg`, `.json`,
`.md`. Keeping scenes and resources as text is what makes review and merge possible.

**Binary and LFS-tracked** (`.gitattributes`):

```
*.png  filter=lfs diff=lfs merge=lfs -text
*.jpg  filter=lfs diff=lfs merge=lfs -text
*.wav  filter=lfs diff=lfs merge=lfs -text
*.ogg  filter=lfs diff=lfs merge=lfs -text
*.mp3  filter=lfs diff=lfs merge=lfs -text
*.ttf  filter=lfs diff=lfs merge=lfs -text
*.aseprite filter=lfs diff=lfs merge=lfs -text
*.psd  filter=lfs diff=lfs merge=lfs -text
```

Facts:

- `.gitattributes` only affects files added **after** it exists. Retro-tracking existing binaries
  requires `git lfs migrate import`, which **rewrites history** - an irreversible operation that
  requires a human gate and coordination with every clone.
- LFS storage and bandwidth are quota-limited on hosted providers; large-asset churn is a cost, not
  just a size issue.
- Merge conflicts in `.tscn` are resolvable by hand only if scenes stay small - another reason for
  scene granularity rules.
- `.uid` files (if produced by the installed version) are text and are committed - **VERIFY**.

## GitHub Actions facts

| Fact | Detail |
|------|--------|
| Checkout with LFS | `actions/checkout@v4` with `with: lfs: true`, otherwise LFS files arrive as pointer text and the export silently ships broken assets |
| Engine on the runner | Either a container image with Godot + templates preinstalled, or a download step that pins the exact version and the matching templates (**VERIFY** the chosen approach) |
| Template location | Export templates are installed under the user data dir; the CI step must place them where the binary looks (**VERIFY** the path for 4.5) |
| Caching | `.godot/` import cache and the templates directory are the two caches worth keeping; a stale `.godot/` cache produces confusing import errors, so it is keyed by engine version + asset hash |
| Artifacts | `actions/upload-artifact@v4` per platform; artifact names include version and commit sha |
| Secrets | Only via `${{ secrets.* }}` mapped to environment variables in the step that needs them; never echoed, never written into `export_presets.cfg` in the repo |
| Matrix | One job per platform target; a failing platform fails the workflow |
| Permissions | Workflows declare least-privilege `permissions:`; release/tag creation is a separate, manually approved job |

## Release facts

| Item | Rule |
|------|------|
| Version source | A single version string (project setting / build metadata file) that the build reads; artifacts embed it |
| Artifact naming | `<game>-<version>-<platform>-<sha>.zip` |
| Tagging and publishing | **Irreversible**: requires an explicit per-action human order; never automated on push |
| Pre-release checks | Tests green, static gates green, budgets captured on T1, save migration tested against fixtures |

## VERIFY / REVIEW list

1. **VERIFY** `--import` availability and the template install path for 4.5.
2. **VERIFY** GUT CLI flags and its nonzero-exit behavior; assert it in CI.
3. **VERIFY** env-var names for script-encryption secrets (keystore/notarization not applicable
   while the scope is Windows-only).
4. ~~REVIEW platform scope~~ - **RESOLVED 2026-07-25**: Windows only; the CI matrix has one target.
5. **REVIEW** the C# test runner choice (`dotnet test` vs gdUnit4).

## Change Policy

Read-only ground truth. Changes only through the 5-Phase Protocol with an approved manifest naming
this file; every change bumps the version.

| Version | Date | Change | Author |
|---------|------|--------|--------|
| 1.0.0 | 2026-07-25 | Initial context pack (Wave 1). | cs-agentic-system-architect |
| 1.1.0 | 2026-07-25 | Platform scope resolved at the Wave 1 gate: Windows only (two presets). | cs-agentic-system-architect |
