Parent remarks (not ground truth; the spec governs):
1. Working directory: the hub root. Every path in the envelope is hub-relative. Compute each sha256 of the envelope with an inline py -c command that uses hashlib; never type a hash by hand. The dod_rows are A1 to A5. Write the report in English.
2. success_predicate requires an empty deviations list and passing checks. List under checks_run only commands you ran yourself, each with its real exit code. If one of them did not exit as expected, do not declare success_predicate: explain it and fire escalation_trigger.
3. Shell: py and python are pre-approved, and so are cp, mkdir, sha256sum, ls and cd. Always run Python with -B so that no __pycache__ file appears. No heredocs; use the Edit tool for changes.
4. Five sibling children work in parallel on other files of this engagement, so files you do not own change while you work. Leave them alone. The full unittest suite may fail on a sibling's unfinished work; your acceptance command is the measure.
5. Before you report, run your acceptance command from the hub root and record its real exit code under checks_run (expected_exit_code 0). Nothing under the planning folder is yours.
6. Budget: 45 turns. If you reach it, stop and report what is done and what is not.
7. A plain run of validate_repo.py creates .pyc caches all over the tree until your fix lands. Run it only through the acceptance script, which removes the caches it measures.
