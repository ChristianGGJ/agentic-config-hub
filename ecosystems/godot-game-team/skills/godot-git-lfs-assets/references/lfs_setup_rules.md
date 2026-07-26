## Git LFS Setup Rules

How LFS actually works, what to put in it, the quota facts that surprise teams, and how to verify that it
is working rather than assuming it.

---

## 1. The mechanism

```
working tree:   assets/sprites/hero.png     (the real 40 KB image)
git object:     a ~130-byte pointer file    (oid + size)
LFS store:      the 40 KB payload, fetched on clone/checkout
```

Consequences that follow directly:

1. A clone without LFS installed gets **pointer text where the art should be**. The game then loads
   nothing, and the error looks like a corrupt asset.
2. Git history stays small because it stores pointers, not versions of the binary.
3. LFS is a **filter**, applied at add time. Existing history is untouched (see the migrate procedure).
4. `git lfs ls-files` is the ground truth for what is actually tracked - not `.gitattributes`, which is
   only the intent.

---

## 2. What belongs in LFS

| Category | Examples | In LFS? |
|----------|----------|---------|
| Final art | `.png`, `.jpg`, `.webp`, `.tga` | Yes |
| Source art | `.psd`, `.aseprite`, `.kra`, `.xcf` | Yes (large, rarely diffed) |
| Audio | `.wav`, `.ogg`, `.mp3`, `.flac` | Yes |
| Fonts | `.ttf`, `.otf`, `.woff2` | Yes |
| Video | `.mp4`, `.webm` | Yes - and question whether it belongs in the repo at all |
| Godot scenes/resources | `.tscn`, `.tres` | **No** - must stay diffable |
| Code | `.gd`, `.cs`, `.gdshader` | **No** |
| Import metadata | `.import`, `.uid` | **No** - text, and part of the asset contract |
| Config | `.cfg`, `.json`, `.yml` | **No** |
| Generated | `.godot/`, `bin/`, `obj/`, `export/` | Not committed at all |

The dividing question is not "is it big?" but **"would a human ever read a diff of it?"** If yes, it stays
text.

---

## 3. Quota and bandwidth (the part that bites later)

| Fact | Consequence |
|------|-------------|
| Hosted LFS storage and **bandwidth** are quota-limited | Every CI run that checks out LFS files consumes bandwidth |
| Every version of a binary is stored | Re-exporting the same atlas ten times stores ten copies |
| CI clones repeatedly | Cache the LFS objects in CI where the provider supports it |
| Deleting a file does not free its LFS storage | The history still references the object |

Practices that keep the bill and the quota sane:

1. Do not commit intermediate exports; commit the source and the final.
2. Keep large source art (multi-hundred-MB `.psd`) in external storage, and commit only the exported sheet -
   with a note in the asset README saying where the source lives.
3. Never commit build artifacts (`.exe`, `.pck`, `.zip`); CI produces them.
4. Prune generated captures and logs from the repository.

---

## 4. CI checkout

```yaml
- uses: actions/checkout@v4
  with:
    lfs: true
```

Without `lfs: true`, the runner gets pointer files, the export "succeeds", and the artifact ships with
missing art. The failure is silent at build time and obvious to the first player - which is why the CI skill
requires a launch check on the downloaded artifact.

---

## 5. Verifying, not assuming

```bash
git lfs install            # once per machine
git lfs ls-files           # what is actually tracked
git lfs status             # what is staged through the filter
git lfs env                # endpoint and configuration

# The real test: a fresh clone in a temp directory
git clone <url> /tmp/verify && cd /tmp/verify && git lfs pull
file assets/sprites/hero.png        # must be a PNG, not ASCII text
```

The `file` check is the one that catches a broken setup: a pointer file reports as ASCII text, and that is
exactly what would have shipped.

---

## 6. Failure modes

| Symptom | Cause | Fix |
|---------|-------|-----|
| Art shows as broken/placeholder after a clone | LFS not installed, or `git lfs pull` not run | Install LFS; re-pull |
| CI artifact has missing art | Checkout without `lfs: true` | Add the flag; re-verify with a launch check |
| A `.png` diff shows text in review | The file was committed **before** the LFS pattern existed | It is in history as a blob; needs migrate |
| Repository is huge despite LFS | Binaries committed before `.gitattributes` | Same - migrate, gated |
| `.tscn` conflicts are unresolvable | Scenes tracked by LFS (rule L2) | Remove the pattern; scenes must be text |
| "This repository is over its data quota" | Bandwidth or storage quota exhausted | Audit large assets; move source art out; enable CI caching |

---

## 7. Checklist before the first art drop

- [ ] `git lfs install` run on every developer machine.
- [ ] `.gitattributes` committed **before** any binary.
- [ ] Text formats explicitly excluded from LFS.
- [ ] `.gitignore` covers the six generated directories.
- [ ] `git lfs ls-files` shows the binaries after the first add.
- [ ] A fresh clone + `git lfs pull` yields real files (`file` confirms the type).
- [ ] CI checkout uses `lfs: true`, and a downloaded artifact launches with real art.
- [ ] `lfs_attributes_auditor.py` exits 0.
