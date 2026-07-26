---
name: "godot-ci-export-pipeline"
description: "Use when a Godot 4 project must build itself: configuring export presets, exporting headless from the command line, wiring a GitHub Actions pipeline that runs tests and static gates before exporting, keeping engine and export-template versions matched, handling build secrets, or validating the setup with export_preset_validator.py."
---

# CI and Export Pipeline for Godot 4

## Overview

A build that only works on one machine is not a deliverable. This skill owns the path from a commit to a
downloadable, launchable artifact: export presets, the headless export command, the CI job that runs the
gates first, and the secret handling that keeps credentials out of the repository.

Platform scope for this project is **Windows only** (`context/ci-build-facts.md`, approved 2026-07-25).
Adding a platform reopens renderer, threading, and secret decisions, so it is an architecture change with a
gate - not a new job in the matrix.

## The five facts that make CI honest

1. **Checkout must use `lfs: true`.** Without it, LFS assets arrive as pointer text, the export succeeds,
   and the artifact ships broken art (rule Q11). Silent at build time, obvious to the first player.
2. **Engine and export templates must match exactly.** A 4.5 project cannot export with 4.4 templates; the
   failure is a nonzero exit, which is exactly what CI is for.
3. **`--headless` everywhere.** A runner has no display (rule Q13).
4. **Tests must be able to fail the job.** GUT needs its exit flag, or CI reports green on a red suite
   (rule Q12) - assert it once by breaking a test on purpose.
5. **The artifact must be downloaded and launched by a human** at least once per release; "it exported" is
   not "it runs" (rule Q14).

## Workflow 1: set up the export presets

**Goal:** one release preset and one debug preset, committed, secret-free.

1. **Phase 1 (read-only)** - read `context/ci-build-facts.md` (commands, scope, secrets) and
   `context/boundaries-and-forbidden-calls.md` (`export_presets.cfg` is a gated file).
2. Create the presets in the editor (Project > Export). The editor rewrites the file, so it is the source of
   truth; `assets/export_presets.example.cfg` is the shape to aim for.
3. Set `export_path` under `build/` (git-ignored) - never into the project source tree (rule Q6).
4. Set `exclude_filter` so `tests/`, fixtures, profiling captures and addons like GUT do not ship (rule Q8).
5. Leave `script_encryption_key` and every password **empty**; they are injected at build time from CI
   secrets (rules Q3-Q5).
6. **Verify:**

   ```bash
   python scripts/export_preset_validator.py export_presets.cfg \
       --require-preset "Windows Desktop" --platforms "Windows Desktop"
   ```

## Workflow 2: wire the CI pipeline

**Goal:** a commit produces a verified artifact, or fails loudly.

1. Start from `assets/godot-ci.yml`. Its step order is the contract:

   ```
   checkout (lfs: true) -> verify LFS payloads -> setup .NET -> cache templates
     -> install engine + matching templates -> --headless --import
     -> static gates (the ecosystem's linters) -> dotnet test -> GUT headless
     -> --headless --export-release -> verify artifact non-empty -> upload
   ```

2. Gates before build: a failing linter should stop the job **before** minutes are spent exporting.
3. Pin versions in `env:` so a runner update cannot silently change the engine.
4. Cache the export templates and the `.godot/` import cache, keyed by engine version - a stale cache
   produces confusing import errors, so the key must change when the engine does.
5. Secrets only through `env:` from `secrets.*`, in the one step that needs them. Never echoed, never
   written into a committed file.
6. **Verify:**

   ```bash
   python scripts/export_preset_validator.py export_presets.cfg --workflow .github/workflows/build.yml
   ```

   Then download the artifact and launch it.

## Workflow 3: release (irreversible - gated)

**Goal:** a tagged, published build that someone can install.

1. Pre-release checks, all of them: tests green, static gates green, budgets captured on T1, save migration
   tested against fixtures (`context/definition-of-done.md`).
2. Version bump in the single source of truth; the artifact name embeds version and commit sha.
3. **HUMAN GATE.** Tagging and publishing are irreversible (`context/ecosystem-overview.md`, action #3) and
   require an explicit per-action order. Release lives in a **separate, manually triggered workflow** -
   never on push.
4. Publish, then verify the published artifact from a clean machine.
5. **Verify:** the downloaded release launches; the version reported in-game matches the tag.

## Rule reference (export_preset_validator.py)

| Rule | Finding | Severity |
|------|---------|----------|
| Q1 | Required preset missing | BLOCKING |
| Q2 | Empty `export_path` | BLOCKING |
| Q3 | PCK encryption enabled with no key | BLOCKING |
| Q4 | Encryption key committed | BLOCKING |
| Q5 | Keystore/store password committed | BLOCKING |
| Q6 | `export_path` inside the project tree | ADVISORY |
| Q7 | Preset outside the declared platform scope | ADVISORY |
| Q8 | `all_resources` with an empty `exclude_filter` | ADVISORY |
| Q9 | Preset without an options section | ADVISORY |
| Q10 | Duplicate preset name | ADVISORY |
| Q11 | Checkout without `lfs: true` | BLOCKING |
| Q12 | No test step before export | ADVISORY |
| Q13 | Export without `--headless` | ADVISORY |
| Q14 | No artifact upload | ADVISORY |

## Tools

```bash
python scripts/export_preset_validator.py --help
python scripts/export_preset_validator.py assets/export_presets.example.cfg --workflow assets/godot-ci.yml
python scripts/export_preset_validator.py export_presets.cfg --json | python -m json.tool > /dev/null
```

## References

| File | Contents |
|------|----------|
| `references/export_and_ci_rules.md` | Export commands and flags, template version matching, the `.godot` cache, caching strategy, C# build interaction, and the failure catalogue |
| `references/release_and_secrets.md` | Secret injection at build time, what never enters the repository, versioning and artifact naming, the release gate, and rollback |

## Assets

| File | Use |
|------|-----|
| `assets/export_presets.example.cfg` | Release + debug Windows presets, secret-free, with exclusions - passes the validator |
| `assets/godot-ci.yml` | The full pipeline: LFS checkout, verification, gates, tests, headless export, artifact upload |

## Anti-patterns this skill refuses to produce

- A checkout without `lfs: true`.
- An export whose engine and templates are different versions.
- A test step that cannot fail the job.
- An encryption key or keystore password committed in `export_presets.cfg`.
- `export_path` pointing into the project source tree.
- Shipping `tests/`, fixtures, or the GUT addon inside the release build.
- Tagging or publishing on push, without a human order.
- Declaring a build good because it exported, without launching the artifact.

## Success criteria

1. `export_preset_validator.py` reports **zero BLOCKING** for `export_presets.cfg` and the workflow.
2. CI runs static gates and both test layers **before** exporting, and a failing test fails the job
   (verified by breaking one on purpose).
3. The uploaded artifact launches on a clean machine with real assets.
4. No secret exists in the repository; keys arrive from CI secrets at build time.
5. Release and tagging happen only in a manually approved workflow, after an explicit human order.
