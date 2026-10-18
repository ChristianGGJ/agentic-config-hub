#!/bin/sh
# Guarded headless dispatch of one writing child: no brief, no prompt-audit PASS (both auditors) or a changed
# brief means no dispatch. Usage: dispatch.sh ITEM  (from the hub root)
A=planning/hub-tooling-fixes/audits
I="$1"
[ "$(grep -c '^VERDICT: PASS' "$A/$I-prompt-audit.txt")" = 2 ] || { echo "NO DISPATCH $I: prompt audit not PASS"; exit 3; }
[ "$(sha256sum "$A/$I-brief.md" | cut -d' ' -f1)" = "$(grep -o 'brief sha256 [0-9a-f]*' "$A/$I-prompt-audit.txt" | cut -d' ' -f3)" ] || { echo "NO DISPATCH $I: brief changed"; exit 3; }
claude -p --model sonnet --tools "Read,Grep,Glob,Edit,NotebookEdit,Write,Bash" --strict-mcp-config --permission-mode acceptEdits --allowedTools "Bash(py *)" "Bash(python *)" "Bash(cp *)" "Bash(mkdir *)" "Bash(sha256sum *)" "Bash(ls *)" "Bash(cd *)" --output-format stream-json --verbose --no-session-persistence < "$A/$I-brief.md" > "$A/$I-run.jsonl" 2> "$A/$I-run.stderr"
echo "$I child exit $?"
