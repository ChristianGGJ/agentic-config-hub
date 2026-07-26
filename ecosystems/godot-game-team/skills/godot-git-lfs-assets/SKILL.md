---
name: "godot-git-lfs-assets"
description: "Use when a Godot 4 repository must handle binary assets: setting up Git LFS patterns before the first art drop, keeping .tscn/.tres text and diffable, ignoring generated directories (.godot/, bin/, obj/), diagnosing repository bloat, planning a git lfs migrate history rewrite, or auditing hygiene with lfs_attributes_auditor.py."
---

# Git and LFS for Godot Asset Repositories

## Overview

A game repository grows in two dimensions: **text** (scenes, scripts, resources) that must stay diffable,
and **binaries** (art, audio, fonts) that must never sit in Git's object store uncompressed. Getting the
split wrong is cheap to fix on day one and expensive forever after, because Git history is permanent.

This skill owns repository hygiene: LFS patterns, ignore rules, size discipline, and the one irreversible
operation in the set - `git lfs migrate`.

## The two rules that must be right before the first art drop

1. **Binaries in LFS.** `.png`, `.wav`, `.psd`, `.ttf` and friends are stored as pointers; the payload
   lives in LFS (rule L1).
2. **Text never in LFS.** `.tscn`, `.tres`, `.gd`, `.cs`, `.gdshader` stay plain text, because a scene in
   LFS cannot be diffed, reviewed, or merged (rule L2).

Both belong in `.gitattributes` **committed before the assets arrive**. `.gitattributes` only affects files
added *after* it exists, which is why this is a day-one decision and not a cleanup task.

## Workflow 1: set up a new repository

**Goal:** hygiene that holds for the project's life.

1. **Phase 1 (read-only)** - read `context/ci-build-facts.md` (git rules, what is committed) and
   `context/boundaries-and-forbidden-calls.md` (gated files, secrets).
2. Install LFS once per machine: `git lfs install`.
3. Copy `assets/gitattributes.template` to `.gitattributes` and
   `assets/gitignore.template` to `.gitignore`. Commit them **first**.
4. Confirm the split:

   ```bash
   python scripts/lfs_attributes_auditor.py . --max-file-mb 50
   ```

5. Add assets. Verify LFS actually took them: `git lfs ls-files` lists the payloads, and a fresh clone with
   `git lfs pull` produces real files, not pointer text.
6. **Verify:** auditor exits 0; CI checkout uses `lfs: true` (see the CI skill); a downloaded build artifact
   shows real art, not placeholder squares.

## Workflow 2: audit an existing repository

**Goal:** find what is already wrong, and separate "fixable now" from "needs a history rewrite".

1. Run the auditor. Every finding falls into one of two classes:

   | Class | Findings | Fix |
   |-------|----------|-----|
   | Fixable now | L2 (text in LFS), L3 (missing ignores), L7 (dead patterns), L8 (secrets present) | Edit the files, remove the secret, rotate the credential |
   | Needs history rewrite | L1 / L4 for binaries **already committed** | `git lfs migrate` - irreversible, gated |

2. Fix the first class immediately; it is pure editing.
3. For the second class, follow Workflow 3. Do not "just add the pattern and move on": the pattern only
   covers future files, so the repository keeps carrying the old blobs.
4. **Verify:** auditor findings reduced to only those that require the rewrite, and those are recorded as a
   work item.

## Workflow 3: `git lfs migrate` (irreversible - gated)

**Goal:** move existing binaries into LFS without losing anyone's work.

1. This **rewrites history**: every commit hash after the migration point changes. Everyone re-clones.
2. Prepare the change manifest: which patterns, which branches, who is affected, when the freeze happens.
3. **HUMAN GATE** (`context/ecosystem-overview.md`, irreversible action #2). No approval, no migration.
4. Announce a freeze; make sure every collaborator has pushed.
5. Back up the repository (a full clone, kept aside) - the only rollback that exists.
6. Run the migration on a clone first, verify, then on the real repository:

   ```bash
   git lfs migrate import --include="*.png,*.wav,*.psd" --everything
   ```

7. Force-push per the team's process, then have **everyone re-clone**. A stale clone will fight the new
   history and can resurrect the old blobs.
8. **Verify:** `git lfs ls-files` covers the migrated types; repository size dropped; CI passes on a fresh
   clone; every collaborator confirms a working re-clone.

## Rule reference (lfs_attributes_auditor.py)

| Rule | Finding | Severity |
|------|---------|----------|
| L1 | Binary extension present with no LFS pattern | BLOCKING |
| L2 | Text extension covered by an LFS pattern | BLOCKING |
| L3 | Required ignore missing | BLOCKING |
| L4 | File over the size ceiling, not LFS-covered | BLOCKING |
| L5 | Binary payload over the repository ceiling | WARN |
| L6 | No `.gitattributes` | BLOCKING |
| L7 | LFS pattern matching no file | WARN |
| L8 | Credential-like file committed, or a password in `export_presets.cfg` | BLOCKING |

The report ends with a ready-to-paste `.gitattributes` block for whatever is missing, plus the history
warning.

## Tools

```bash
python scripts/lfs_attributes_auditor.py --help
python scripts/lfs_attributes_auditor.py . --json | python -m json.tool > /dev/null
python scripts/lfs_attributes_auditor.py . --max-file-mb 25 --fail-on any
```

## References

| File | Contents |
|------|----------|
| `references/lfs_setup_rules.md` | How LFS works, what belongs in it, quota and bandwidth facts, CI checkout, verifying pointers vs payloads, and the failure modes |
| `references/repo_hygiene_and_history.md` | What is committed and what is not, scene mergeability, secret handling, size diagnosis, and the migrate procedure with its rollback |

## Assets

| File | Use |
|------|-----|
| `assets/gitattributes.template` | LFS patterns for images, source art, audio, fonts, video - with text formats explicitly excluded |
| `assets/gitignore.template` | Generated dirs, C# artifacts, editor noise, secrets, and a note on what is intentionally committed |

## Anti-patterns this skill refuses to produce

- `.tscn` or `.tres` tracked by LFS (kills diff, review, and merge).
- Adding art before `.gitattributes` exists.
- Committing `.godot/`, `bin/`, `obj/`, `build/`, or `export/`.
- A keystore, `.pem`, or a password inside `export_presets.cfg` in the repository.
- Running `git lfs migrate` without a gate, a freeze, and a backup clone.
- Assuming a new LFS pattern retroactively fixes existing history.
- A CI checkout without `lfs: true`, which ships pointer text as art.

## Success criteria

1. `lfs_attributes_auditor.py` reports **zero BLOCKING** at the repository root.
2. `git lfs ls-files` covers every binary type present; `.tscn`/`.tres` are absent from it.
3. A fresh clone plus `git lfs pull` produces real assets, and a CI artifact launches with real art.
4. No credential file and no password in any committed configuration.
5. Any history rewrite passed a HUMAN GATE, had a backup clone, and every collaborator re-cloned.
