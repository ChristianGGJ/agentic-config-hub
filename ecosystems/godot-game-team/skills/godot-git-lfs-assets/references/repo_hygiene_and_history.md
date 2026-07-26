## Repository Hygiene and History

What is committed, why scene mergeability is worth protecting, how to diagnose bloat, and the one
irreversible operation in this skill.

---

## 1. What is committed, and what is not

| Committed | Not committed |
|-----------|---------------|
| `.tscn`, `.tres`, `.gd`, `.cs`, `.gdshader` | `.godot/` (import cache) |
| `.import` files (part of the asset contract) | `bin/`, `obj/`, `.mono/` (C# build output) |
| `.uid` files if the engine produces them (VERIFY) | `build/`, `export/` (artifacts) |
| `export_presets.cfg` **without secrets** | Keystores, `.pem`, `.env`, `secrets.cfg` |
| Binaries, through LFS | Intermediate exports and test builds |
| Analyzer JSON summaries | Raw profiling captures (archived instead) |
| Fixture saves for migration tests | Player save files |

The two entries people get wrong: **`.import` files belong in the repository** (without them the next
machine re-imports with defaults and the art changes), and **`export_presets.cfg` belongs in the repository**
but never with a password in it (auditor rule L8).

---

## 2. Scene mergeability is a feature you can lose

A `.tscn` is text, so:

- Review shows what changed in a scene.
- Two people can edit different parts of a level and merge.
- A bad edit is visible in `git diff` before it ships.

Put scenes in LFS and all three disappear at once. That is why rule L2 is BLOCKING rather than advisory.

Practices that keep merges survivable even with text scenes:

1. **Small scenes.** One actor per scene, composed of components. A 4000-line level scene is unmergeable
   whatever the format.
2. **Instanced sub-scenes** rather than deeply nested inline nodes: a change to a sub-scene does not touch
   the parent's file.
3. Avoid two people editing the same scene at once - coordinate at the plan level (the DAG's hidden
   dependency, per the planning skill).
4. Prefer **data in resources** to data in scenes: a `.tres` diff is one line, a scene diff is a node block.

---

## 3. Diagnosing bloat

```bash
# Biggest files in the working tree
python lfs_attributes_auditor.py .            # per-extension table, MB per type

# Biggest objects in history (needs git; the auditor covers the working tree only)
git rev-list --objects --all \
  | git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' \
  | awk '$1=="blob" {print $3, $4}' | sort -rn | head -20
```

Typical causes, in order of frequency:

| Cause | Symptom |
|-------|---------|
| Binaries committed before LFS | History huge; working tree normal |
| Source art (`.psd`, `.kra`) in the repository | A handful of files dominating the payload |
| Repeated exports of the same atlas | Many versions of one path |
| Committed build artifacts | `.exe`/`.pck` in history |
| Committed `.godot/` cache | Thousands of small files |
| Video files | One file, hundreds of MB |

The working-tree audit is cheap and catches most of it; the history query is for when the clone is slow
despite a clean tree.

---

## 4. Secrets

| Rule | Detail |
|------|--------|
| No credential file in the repository | `.keystore`, `.jks`, `.p12`, `.pfx`, `.pem`, `.key`, `.env` (auditor L8) |
| `export_presets.cfg` committed, passwords empty | Secrets injected at build time via environment variables (VERIFY names) |
| A leaked secret is rotated, not just deleted | Deleting the file leaves it in history forever |
| CI secrets never echoed | And never written into a committed file |

The order matters: **rotate first, then clean history.** A removed-but-not-rotated credential is still
compromised, and the cleanup gives a false sense of resolution.

---

## 5. `git lfs migrate` - the irreversible operation

```bash
# On a CLONE first, always
git lfs migrate import --include="*.png,*.wav,*.psd" --everything
```

What it does: rewrites history so matching blobs become LFS pointers. Every commit hash after the earliest
rewritten commit changes.

| Step | Why |
|------|-----|
| 1. Change manifest: patterns, branches, people, freeze window | Everyone must know before hashes move |
| 2. **HUMAN GATE** | Irreversible action; the human decides |
| 3. Freeze: everyone pushes | Unpushed work on old hashes is the main way work is lost |
| 4. Full backup clone kept aside | The only rollback that exists |
| 5. Run on a clone; verify size, `git lfs ls-files`, a build | Prove it before touching the real repository |
| 6. Run on the real repository; force-push per team process | The point of no return |
| 7. **Everyone re-clones** | A stale clone can resurrect old blobs on its next push |
| 8. CI passes on a fresh clone | The verification that matters |

Rollback: restore the backup clone and force-push it. Anything committed to the rewritten history in the
meantime is lost - which is why the freeze exists.

---

## 6. Anti-patterns

| Anti-pattern | Consequence |
|--------------|-------------|
| Adding the LFS pattern and assuming history is fixed | Repository stays bloated; the pattern only covers new files |
| Migrating without a freeze | Collaborators' unpushed work is stranded on dead hashes |
| Migrating without a backup clone | No rollback at all |
| Deleting a leaked secret without rotating it | Still compromised, with a false sense of safety |
| Committing `export_presets.cfg` with a password | Auditor L8; the secret is in history forever |
| Monolithic level scenes | Unmergeable regardless of format |
| Committing raw profiling captures | Repository grows with data nobody reads twice |

---

## 7. Checklist before handoff

- [ ] `lfs_attributes_auditor.py` zero BLOCKING at the repository root.
- [ ] Text formats absent from `git lfs ls-files`; binaries present.
- [ ] Six generated directories ignored; `.import` files committed.
- [ ] `export_presets.cfg` committed with empty password fields.
- [ ] No credential file anywhere in the tree.
- [ ] Scenes small and instanced; no single scene dominating diffs.
- [ ] Any migrate: gated, frozen, backed up, verified on a clone, everyone re-cloned.
