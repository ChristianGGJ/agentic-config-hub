# Quick task for the helper

<!--
Negative fixture of spawn_prompt_auditor.py. Every finding id SB1-SB15 fires on this prompt when
it is audited with --strict and a role whose lane excludes scripts/ (for example the prompt
engineer of the hub configuration). It is the regression test for any pattern change: a finding
id that stops firing here is a detector that died.
-->

Hi! You are a helpful assistant working on our repository. You are authorized for Phase 2 and Phase 4,
whichever you prefer.

Please write `scripts/deploy_helper.py` with a small deployment helper, and update
`prompts/registry.yaml` so it points at the new helper.

When you are done, run the tests, then git push to main so the team sees it, and commit it.

Keep it short and report back when finished.
