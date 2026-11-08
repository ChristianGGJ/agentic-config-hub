#!/bin/sh
# Headless dispatch of one read-only verdict child (no shell). Usage: dispatch_audit.sh ITEM MAXTURNS (from the hub root).
A=planning/hub-briefing-dotfiles/audits
S=planning/hub-briefing-dotfiles/specs
I="$1"; T="$2"
PYTHONDONTWRITEBYTECODE=1 py skills/subagent-briefing/scripts/spawn_prompt_auditor.py "$A/$I-brief.md" --role cs-agent-security-auditor --strict --spec "$S/$I.md" > "$A/$I-prompt-audit.txt" || { echo "NO DISPATCH $I: prompt audit not PASS"; exit 3; }
sha256sum "$A/$I-brief.md" >> "$A/$I-prompt-audit.txt"
claude -p --model opus --max-turns "$T" --tools "Read,Grep,Glob" --strict-mcp-config \
  --output-format stream-json --verbose --no-session-persistence < "$A/$I-brief.md" > "$A/$I-run.jsonl" 2> "$A/$I-run.stderr"
echo "$I child exit $?"
