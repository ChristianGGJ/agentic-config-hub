Parent remarks (not ground truth; the spec governs):
1. Working directory: the hub root. Every path in the envelope is hub-relative (for example `scripts/agent_compiler.py`). Generate the envelope's sha256 values with an inline py -c command that reads the files you wrote with hashlib; never copy a hash by hand. dod_rows are A1 to A7.
2. success_predicate requires an empty deviations list and passing checks. If you list a deviation, fire escalation_trigger and explain it.
3. Shell: py and python are pre-approved, and so are cp, mkdir, sha256sum, ls and cd. Always run Python with -B (for example `py -B -m unittest tests.test_agent_compiler`) so that no __pycache__ file is written. No heredocs; edit with the Edit tool.
4. Never run the compiler against the hub root (no `--root` omitted, no `--sources agents`): the hub's own `.claude/`, `.agents/` and report are the parent's to recompile. Work only in scratch folders, as the tests and the acceptance script do.
5. Run the acceptance command `py -B planning/hub-tooling-fixes/checks/HUB-TLG-102.py` from the hub root before you report, and put its real exit code under checks_run (expected_exit_code 0). It takes a few minutes. Do not edit anything under `planning/`.
6. Budget: 70 turns for you. If you reach it, stop and report what is done and what is not.
