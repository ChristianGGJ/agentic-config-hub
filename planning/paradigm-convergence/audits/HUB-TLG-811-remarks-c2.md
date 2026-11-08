Cycle 2 of HUB-TLG-811 (remediation). The parent verified cycle 1: the config, builder, test file and fixture are in place and A1-A6 PASS on the parent's re-run; A7 and A8 fail only on registration drift, which the parent fixes in ARC-812b after this cycle. Do not edit those four files again.

Open from cycle 1:

1. Content item 4 (`skills/subagent-briefing/SKILL.md`) was not written. Write it now; the spec's new row A9 checks it.
2. The cycle 1 envelope listed `files_written` as empty although four files were written. That is a malformed handoff (spawn-contract section 7, step 1). In this cycle `files_written` must list every file you write, each with its sha256 (`py -c "import hashlib,sys;print(hashlib.sha256(open(sys.argv[1],'rb').read()).hexdigest())" <path>` or `sha256sum <path>`).
3. Spec revision r3 corrected item 5: RED tests fail on the baseline scripts; regression tests pass on the baseline and after. No test change is requested in this cycle.

Done means: A1-A6 and A9 PASS; A7 and A8 may still fail on registration drift only, reported as in the spec.
