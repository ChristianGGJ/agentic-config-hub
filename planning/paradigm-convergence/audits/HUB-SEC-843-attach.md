# HUB-SEC-843 attachment - tool output the parent ran (2026-11-09T21:45:47Z)

Read every file from disk. Before-copies of this amendment are in planning/paradigm-convergence/baseline-w4c/ (SHA256SUMS there).

## sha256 of every path on the spec's Reviewed line

```
cff7b661ebcae857f55e8aaa1081f45385ca0205d8f51527db99995a83460fd5  planning/paradigm-convergence/checks/verify_return.py
4a5b3843e19d240e5e4c54b076c234e925da62ffaabb18bc9ea93fa6413985a8  planning/paradigm-convergence/checks/HUB-ARC-843.py
7195fd95d2774bed39ebec762082ce86504431f3275b2a19c8e955abfaa0f82a  planning/paradigm-convergence/checks/HUB-ARC-845.py
8afd6ef71194b4e5a0ed0503117f34b07eaab77dbbb21f20e21764e7a3c35335  planning/paradigm-convergence/audits/HUB-ARC-845-red.txt
ed3e27ac2d7b217a07cb3e7df19cfa1509b2394c428b1a0fe2eb18ccdff7ce1b  planning/paradigm-convergence/audits/HUB-ARC-845-acceptance.txt
6956917bdb789145821e92fe7586a7068692e0f877138ca0ae6822fbd2016ea5  planning/paradigm-convergence/specs/HUB-ARC-845.md
955ddbd2999c7ef205c5b814d267a7a2c5692dbdb04223df51b6e11717c6f9dc  planning/paradigm-convergence/manifest-w4.md
09979fbb105f917adaf358be226aaad90abd5f236bedcd56edcd9744c1e6f77b  planning/paradigm-convergence/baseline-w4c/checks/verify_return.py
635977dfabb4a5cc6cba0ee6623753627a2ab7807e442b6c9e6cdb71ba302123  planning/paradigm-convergence/baseline-w4c/checks/HUB-ARC-843.py
```

## diff of verify_return.py against baseline-w4c

```
9,10c9,10
< Exit 0 only when git is unchanged, every touched file is a scope path or a parent file under
< planning/paradigm-convergence/, the envelope validates and the acceptance command exits 0. Stdlib only.
---
> Exit 0 only when git is unchanged, every touched file is a scope path or one of the files of ITEM under
> planning/paradigm-convergence/audits/, the envelope validates and the acceptance command exits 0. Stdlib only.
32,46c32,38
< def outside_scope(touched, scope):
<     """Touched paths a child must not have written. Only audits/ and the engagement's top-level
<     manifest*.md and handoff*.md are the parent's; a child touching checks/, specs/ or a baseline is
<     flagged (A-W4-1, HUB-SEC-841 open question 1)."""
<     prefix = BASE.replace("\\", "/") + "/"
<     out = []
<     for p in touched:
<         if p in scope or "__pycache__" in p:
<             continue
<         rel = p[len(prefix):] if p.startswith(prefix) else None
<         if rel is not None and (rel.startswith("audits/") or
<                                 ("/" not in rel and rel.endswith(".md") and rel.startswith(("manifest", "handoff")))):
<             continue
<         out.append(p)
<     return out
---
> def outside_scope(touched, scope, item):
>     """Touched paths a child must not have written. Only audits/<item>-* (the brief, snapshot, report
>     and evidence of the item under verification) is the parent's. Every other audits/ path (asset-hash
>     freezes, other verdicts), manifest*.md and handoff*.md (the words of record), checks/, specs/ and
>     the baselines are flagged (A-W4-1 open question 1; A-W4-2, SEC842-01)."""
>     own = BASE.replace("\\", "/") + "/audits/" + item + "-"
>     return [p for p in touched if p not in scope and "__pycache__" not in p and not p.startswith(own)]
100c92
<     outside = outside_scope(touched, a.scope)
---
>     outside = outside_scope(touched, a.scope, a.item)
```

## Runs

```
A1 PASS - SEC842-01: only audits/<ITEM>-* is the parent's; manifests, other audits, checks, specs, baselines flagged (wrong: []; scope path exempt True; main passes the item True)
A2 PASS - guard: HUB-ARC-843.py exit 0; linter --strict exit 0
RESULT: PASS
exit 0
A1 PASS - standard section 4 has the three class guards; Change Log 1.0.1; ASCII; lines outside section 4 kept
A2 PASS - widened rows present True; detection: 841 exit 0, 842 exit 0 before HUB-AGT-843, or 843 hashes frozen True
A3 PASS - verify_return.outside_scope flags checks/, specs/, baseline*/, manifests and other items' audits; exempts the item's own audits ({'planning/paradigm-convergence/checks/HUB-X.py': True, 'planning/paradigm-convergence/specs/HUB-X.md': True, 'planning/paradigm-convergence/baseline-w4b/checks/x.py': True, 'planning/paradigm-convergence/audits/HUB-X-report.md': False, 'planning/paradigm-convergence/manifest-w4.md': True, 'planning/paradigm-convergence/handoff-w4.md': True, 'planning/paradigm-convergence/audits/HUB-Y-report.md': True, 'skills/x/SKILL.md': True})
A4 PASS - HUB-ARC-841.py exit 0 and its docstring names A1..A4
RESULT: PASS
exit 0
```
