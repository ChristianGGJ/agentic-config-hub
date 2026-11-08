#!/bin/sh
# Headless dispatch of one WRITING (phase 4) hub-plane child. Usage: dispatch_w.sh ITEM ROLE MAXTURNS (from the hub root).
A=planning/hub-briefing-dotfiles/audits
S=planning/hub-briefing-dotfiles/specs
I="$1"; R="$2"; T="$3"
PYTHONDONTWRITEBYTECODE=1 py -B skills/subagent-briefing/scripts/spawn_prompt_auditor.py "$A/$I-brief.md" --role "$R" --strict --spec "$S/$I.md" > "$A/$I-prompt-audit.txt" || { echo "NO DISPATCH $I: prompt audit not PASS"; exit 3; }
sha256sum "$A/$I-brief.md" >> "$A/$I-prompt-audit.txt"
PYTHONDONTWRITEBYTECODE=1 claude -p --model sonnet --max-turns "$T" --tools "Read,Grep,Glob,Edit,NotebookEdit,Write,Bash" --strict-mcp-config \
  --permission-mode acceptEdits \
  --allowedTools "Bash(py *)" "Bash(wc *)" "Bash(ls *)" "Bash(find *)" "Bash(grep *)" "Bash(head *)" "Bash(tail *)" "Bash(cat *)" "Bash(diff *)" "Bash(cmp *)" "Bash(sha256sum *)" "Bash(test *)" "Bash(PYTHONDONTWRITEBYTECODE=1 *)" "Bash(git status *)" "Bash(git diff *)" "Bash(git log *)" "Bash(git show *)" \
  --output-format stream-json --verbose --no-session-persistence < "$A/$I-brief.md" > "$A/$I-run.jsonl" 2> "$A/$I-run.stderr"
echo "$I child exit $?"
