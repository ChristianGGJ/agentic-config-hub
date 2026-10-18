Parent remarks (not ground truth; the spec governs):
1. Working directory: the hub root. Every path in the envelope is hub-relative (for example `skills/subagent-briefing/scripts/spawn_brief_builder.py`). Generate the envelope's sha256 values with an inline py -c command that reads the files you wrote with hashlib; never copy a hash by hand. dod_rows are A1 to A5.
2. success_predicate requires an empty deviations list and passing checks. If you list a deviation, fire escalation_trigger and explain it.
3. Shell: py and python are pre-approved, and so are cp, mkdir, sha256sum, ls and cd. No heredocs; edit with the Edit tool. Run tests with `py -m unittest tests.test_subagent_briefing`.
4. Run the acceptance command `py planning/hub-tooling-fixes/checks/HUB-TLG-101.py` from the hub root before you report, and put its real exit code under checks_run (expected_exit_code 0). It takes about two minutes. Do not edit anything under `planning/`; the baseline copy under `planning/hub-tooling-fixes/baseline/HUB-TLG-101/` is the parent's.
5. Budget: 45 turns for you. If you reach it, stop and report what is done and what is not.
