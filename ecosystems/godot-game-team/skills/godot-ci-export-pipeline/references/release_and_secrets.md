## Release and Secrets

How build secrets reach the build without entering the repository, how a release is versioned and named, why
publishing is gated, and what rollback means once something is public.

---

## 1. Secret injection at build time

```yaml
- name: Export release build
  env:
    GODOT_SCRIPT_ENCRYPTION_KEY: ${{ secrets.GODOT_SCRIPT_ENCRYPTION_KEY }}
  run: godot --headless --export-release "${EXPORT_PRESET}" "${ARTIFACT_DIR}/game.exe"
```

Rules:

1. The secret is referenced in **one step**, the one that needs it. Job-wide env exposes it to every step,
   including third-party actions.
2. `export_presets.cfg` is committed with **empty** key and password fields (validator Q4/Q5). VERIFY the
   environment-variable names the installed Godot version reads.
3. Never `echo` a secret, never write it into a file the workflow later uploads, and never put it in a cache
   key.
4. A leaked secret is **rotated first**, then cleaned from history. Cleaning without rotating leaves the
   credential valid and creates a false sense of resolution.
5. Debug and release may share a key or not - decide deliberately; a shared key means a debug build can read
   release data.

---

## 2. What never enters the repository

| Item | Where it lives instead |
|------|------------------------|
| Script encryption key | CI secret, injected at export |
| Keystore / signing certificate | CI secret store or the platform's own service |
| Store credentials | The publishing platform's own tooling |
| API tokens (analytics, crash reporting) | CI secret, injected at build |
| `.env`, `secrets.cfg` | `.gitignore`d; never committed even locally |

The auditor from the LFS skill (rule L8) and this validator (Q4/Q5) both check the two files where these
leak most often: `export_presets.cfg` and stray keystore files.

---

## 3. Versioning and artifact naming

| Item | Rule |
|------|------|
| Single source of truth | One version string the build reads (project setting or a generated metadata file) |
| Artifact name | `<game>-<version>-<platform>-<sha>.zip` - version for humans, sha for support |
| In-game display | The build shows its version somewhere reachable, so a bug report can name it |
| Tag | Matches the version exactly; never re-pointed after publishing |

The sha in the artifact name is what makes a bug report actionable six weeks later: the version alone is
ambiguous across rebuilds.

---

## 4. The release gate

Publishing is **irreversible** (`context/ecosystem-overview.md`, action #3): once a build is downloadable,
it exists on players' disks whatever happens next.

```
pre-release checks (all of them)
   -> version bump + artifact built and verified
      -> HUMAN GATE: explicit per-action order
         -> manually triggered release workflow (never on push)
            -> publish -> verify from a clean machine
```

Pre-release checks, from `context/definition-of-done.md`:

- [ ] Tests green (both layers), static gates green.
- [ ] Budgets captured on T1 with no stutters and no category over budget.
- [ ] Save migration tested against every supported fixture version.
- [ ] Export validated (`export_preset_validator.py` zero BLOCKING).
- [ ] Artifact downloaded and launched on a clean machine.
- [ ] Version bumped and visible in-game.

A release workflow that triggers on push is the single most common way an unfinished build reaches players.
Keep it `workflow_dispatch` only.

---

## 5. Rollback, honestly

| Situation | Rollback |
|-----------|----------|
| Artifact not yet published | Delete it; no consequences |
| Published, nobody downloaded | Unpublish; treat as never released |
| Published and downloaded | **No rollback.** Only a new release fixes it |
| Published with a save-format migration | Worse: players who ran it have migrated saves the previous build cannot read (see the save skills) |
| Secret leaked in a published build | Rotate the secret; the leaked one is compromised permanently |

The last two rows are why the save-migration gate and the secret rules exist upstream: a release amplifies
whatever it carries, and the only defense is not shipping the mistake.

---

## 6. Separate workflows, separate permissions

| Workflow | Trigger | Permissions |
|----------|---------|-------------|
| `build.yml` | push, PR | `contents: read` |
| `release.yml` | `workflow_dispatch` only | Whatever publishing requires, and nothing more |

Least privilege is not ceremony here: a build workflow that can create releases can be made to create one by
any change that reaches it. Splitting them means the dangerous permission exists only in the workflow a
human starts by hand.

---

## 7. Checklist before a release

- [ ] Every pre-release check above is green and recorded in the handoff.
- [ ] Version bumped in the single source of truth and visible in-game.
- [ ] Artifact named with version + sha, downloaded, launched on a clean machine.
- [ ] No secret in the repository; keys injected at build time only.
- [ ] Release workflow is manual, minimally permissioned, and separate from build.
- [ ] HUMAN GATE passed with an explicit per-action order.
- [ ] Rollback consequences understood and stated (especially for save migrations).
