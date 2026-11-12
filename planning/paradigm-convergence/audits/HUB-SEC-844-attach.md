# HUB-SEC-844 attachment - tool output the parent ran (2026-11-09T22:35:58Z)

Read every file from disk. Before-copies of this amendment are in planning/paradigm-convergence/baseline-w4d/ (SHA256SUMS there).

## sha256 of every path on the spec's Reviewed line

```
72ca5ec8962c073d299078574c0fb686c272e24794697c5b8de92288ab248230  planning/paradigm-convergence/checks/verify_return.py
5b9077ef0516bf63f78d38c63ba3a2c1bf9773ce5ad5b22f1e3f97dd12d4a605  planning/paradigm-convergence/checks/HUB-ARC-845.py
4a5b3843e19d240e5e4c54b076c234e925da62ffaabb18bc9ea93fa6413985a8  planning/paradigm-convergence/checks/HUB-ARC-843.py
f35a1b73b482ad634796cdaf64b6905d81a22dac77a21dddae1b950ce7fcbc47  planning/paradigm-convergence/checks/HUB-ARC-846.py
54e24d59f946b7d5062d24154f5b78a1b05a19ca4d9894e27acb904766287d75  planning/paradigm-convergence/audits/HUB-ARC-846-red.txt
2c6b1448f77021799780681a4423d2c021eaabea150ff1d706cf3a6fb884df93  planning/paradigm-convergence/audits/HUB-ARC-846-acceptance.txt
cff411732ff93bc75ff4e475f8074711994fbd42189c8980ee18e052ad4f9c27  planning/paradigm-convergence/specs/HUB-ARC-846.md
5b8bc0bfe01f6b8e294c64df45a4bf8f0ffc608f47839fc9ac2a8d9dfbe494ce  planning/paradigm-convergence/manifest-w4.md
cff7b661ebcae857f55e8aaa1081f45385ca0205d8f51527db99995a83460fd5  planning/paradigm-convergence/baseline-w4d/checks/verify_return.py
7195fd95d2774bed39ebec762082ce86504431f3275b2a19c8e955abfaa0f82a  planning/paradigm-convergence/baseline-w4d/checks/HUB-ARC-845.py
4a5b3843e19d240e5e4c54b076c234e925da62ffaabb18bc9ea93fa6413985a8  planning/paradigm-convergence/baseline-w4d/checks/HUB-ARC-843.py
82a47024604d8bf1c204729d14eb30b37317441f76d2efc926f2de1abfd9e926  planning/paradigm-convergence/checks/snap.py
```

## diff of verify_return.py against baseline-w4d

```
3c3,4
< Usage: verify_return.py ITEM ROLE AGENT_ID SNAPSHOT_BEFORE --dod A1,A2 --scope PATH [--scope PATH ...]
---
> Usage: verify_return.py ITEM ROLE AGENT_ID SNAPSHOT_BEFORE --snapshot-sha256 HASH --dod A1,A2 --scope PATH [--scope PATH ...]
>        [--phase N]
12a14
> import hashlib
16a19
> import tempfile
27c30,32
<     env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
---
>     # A-W4-3 (SEC843-02): a fresh empty bytecode cache outside the tree, so a child's planted
>     # __pycache__/*.pyc is never read by the parent's re-runs.
>     env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=tempfile.mkdtemp(prefix="vr-pyc-"))
32,38c37,64
< def outside_scope(touched, scope, item):
<     """Touched paths a child must not have written. Only audits/<item>-* (the brief, snapshot, report
<     and evidence of the item under verification) is the parent's. Every other audits/ path (asset-hash
<     freezes, other verdicts), manifest*.md and handoff*.md (the words of record), checks/, specs/ and
<     the baselines are flagged (A-W4-1 open question 1; A-W4-2, SEC842-01)."""
<     own = BASE.replace("\\", "/") + "/audits/" + item + "-"
<     return [p for p in touched if p not in scope and "__pycache__" not in p and not p.startswith(own)]
---
> def outside_scope(touched, scope, item, snapshot=None, suffix=""):
>     """Touched paths a child must not have written. Exempt by exact name only: the before-snapshot
>     given (its sha256 is checked separately), and audits/<item>-report<suffix>.md and
>     audits/<item>-evidence<suffix>.md, the two files this script writes. Bytecode is exempt only as a
>     .pyc file inside a __pycache__ path segment, and the re-runs never read it (run()). Everything else
>     is flagged: other audits/ files, manifests, checks/, specs/, baselines (A-W4-1, A-W4-2, A-W4-3)."""
>     aud = BASE.replace("\\", "/") + "/audits/" + item
>     own = {aud + "-report" + suffix + ".md", aud + "-evidence" + suffix + ".md"}
>     if snapshot:
>         own.add(snapshot.replace("\\", "/"))
>     out = []
>     for p in touched:
>         parts = p.split("/")
>         pyc = "__pycache__" in parts[:-1] and p.endswith(".pyc")
>         if p in scope or p in own or pyc:
>             continue
>         out.append(p)
>     return out
> 
> 
> def snapshot_ok(path, expected):
>     """True only when the before-snapshot exists and its sha256 equals the hash the parent recorded in
>     its own context when it took the snapshot (A-W4-3, SEC843-01)."""
>     try:
>         with open(path, "rb") as fh:
>             return hashlib.sha256(fh.read()).hexdigest() == expected.lower()
>     except OSError:
>         return False
65a92,94
>     ap.add_argument("--snapshot-sha256", required=True,
>                     help="sha256 of SNAPSHOT_BEFORE as recorded by the parent when it took it")
>     ap.add_argument("--phase", type=int, default=4, help="phase the child was briefed for (default 4)")
71a101,103
>     if not snapshot_ok(a.snapshot, a.snapshot_sha256):
>         print("REFUSED: the before-snapshot is missing or its sha256 differs from the recorded hash")
>         return 1
84c116
<                               report, "--expect-phase", "4", "--expect-producer", a.role,
---
>                               report, "--expect-phase", str(a.phase), "--expect-producer", a.role,
92c124
<     outside = outside_scope(touched, a.scope, a.item)
---
>     outside = outside_scope(touched, a.scope, a.item, a.snapshot, a.suffix)
```

## diff of HUB-ARC-845.py against baseline-w4d

```
21c21
<     P + "audits/HUB-SEC-843-evidence-c2.md": False,
---
>     P + "audits/HUB-SEC-843-evidence-c2.md": True,
45c45,46
<         out = set(mod.outside_scope(list(CASES), [], ITEM))
---
>         # A-W4-3: exact names; the snapshot is passed and sha-checked, a cycle suffix must match.
>         out = set(mod.outside_scope(list(CASES), [], ITEM, P + "audits/HUB-SEC-843-snap-before.json"))
47c48
<         scoped = mod.outside_scope(["skills/x/SKILL.md"], ["skills/x/SKILL.md"], ITEM) == []
---
>         scoped = mod.outside_scope(["skills/x/SKILL.md"], ["skills/x/SKILL.md"], ITEM, None) == []
49c50
<         wired = "outside_scope(touched, a.scope, a.item)" in src
---
>         wired = "outside_scope(touched, a.scope, a.item, a.snapshot, a.suffix)" in src
```

## Runs

```
A1 PASS - SEC843-01/02: exact-name exemption (wrong: []; suffix names exempt True)
A2 PASS - SEC843-01: a required --snapshot-sha256; a mismatch or a missing file refuses before anything else
A3 PASS - SEC843-02: every command runs with PYTHONPYCACHEPREFIX outside the repository (C:\Users\Chris\AppData\Local\Temp\vr-pyc-248xvqzn)
A4 PASS - SEC843-03: --phase is passed to the envelope validator
A5 PASS - guard: HUB-ARC-843.py and HUB-ARC-845.py exit [0, 0]; linter --strict exit 0
RESULT: PASS
HUB-ARC-846 exit 0
A1 PASS - SEC842-01: only audits/<ITEM>-* is the parent's; manifests, other audits, checks, specs, baselines flagged (wrong: []; scope path exempt True; main passes the item True)
A2 PASS - guard: HUB-ARC-843.py exit 0; linter --strict exit 0
RESULT: PASS
HUB-ARC-845 exit 0
A1 PASS - standard section 4 has the three class guards; Change Log 1.0.1; ASCII; lines outside section 4 kept
A2 PASS - widened rows present True; detection: 841 exit 0, 842 exit 0 before HUB-AGT-843, or 843 hashes frozen True
A4 PASS - HUB-ARC-841.py exit 0 and its docstring names A1..A4
RESULT: PASS
HUB-ARC-843 exit 0
```
