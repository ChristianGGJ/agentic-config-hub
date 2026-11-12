# HUB-SEC-844 - parent evidence

- prompt sent identical to the audited brief: True
- child tool calls (transcript tool_use entries): 18
- envelope validator exit: 0
- git unchanged: True (snap exit 0)
- touched files: planning/paradigm-convergence/audits/HUB-SEC-844-report.md, planning/paradigm-convergence/audits/HUB-SEC-844-snap-before.json
- touched outside scope: none
- acceptance `exit 0` exit: 0
- RESULT: PASS

## Envelope validator

```
VERDICT: PASS (0 finding(s))
```

## Acceptance re-run

```

```

## Verdict binding and pinned hashes (parent)

- Run as `py -I -B checks/verify_return.py ... --snapshot-sha256 1783...c1e1 --phase 1 --accept "exit 0"`; the snapshot hash matched; the phase-1 envelope validated (exit 0).
- Hand comparison at return, against the hashes the parent recorded in its context right after `snap.py take` (spec HUB-ARC-846 R2), all equal:
  - `audits/HUB-SEC-844-snap-before.json` 178353062862224e294a5dcf2bc1009d7c81e6ff03ef53288acefd727a04c1e1
  - `checks/snap.py` 82a47024604d8bf1c204729d14eb30b37317441f76d2efc926f2de1abfd9e926
  - `checks/verify_return.py` 72ca5ec8962c073d299078574c0fb686c272e24794697c5b8de92288ab248230
  - not pinned at the snapshot (SEC844-03), current: `handoff_envelope_validator.py` c6264b4bad284fb25a9d31e4ee692367c522f8ebc7978c24c272a8be8c1ae83f, `briefing_lib.py` 8d4bf7948cc52e36d988d251294659fe6ff084648999eecce283960229fabd24
- Verdict stored verbatim: `audits/HUB-SEC-844-verdict.md`. Stale check: 12 of 12 attached hashes equal the current sha256.

## Hashes for NOT PROVIDED rows

| Path | sha256 (current; untouched since the before-snapshot) |
|---|---|
| planning/paradigm-convergence/audits/HUB-SEC-843-verdict.md | 0c1674618f9603e9bde624b5867b4ba0d5e3be15c4b106b41a498fc010038ced |
| skills/subagent-briefing/scripts/handoff_envelope_validator.py | c6264b4bad284fb25a9d31e4ee692367c522f8ebc7978c24c272a8be8c1ae83f |

## Answers to the open questions (parent)

1. Before this return, `verify_return.py` was invoked without `-I`; this return used `py -I -B`.
2. Yes, the writing children (cs-agent-designer, cs-tooling-engineer) have a shell.
3. At return, before reading the verdict; recorded above, and from now on in each evidence file.
