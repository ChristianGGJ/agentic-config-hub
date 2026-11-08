#!/bin/bash
# Integration of hub-briefing-dotfiles (run from the hub root). Usage: integrate.sh [compile]. No git write.
H=planning/hub-briefing-dotfiles; OUT=$H/audits/integration.txt
export PYTHONDONTWRITEBYTECODE=1
A=""; for f in agents/cs-*.md; do A="$A --agent $f"; done
{
  echo "Integration run $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  if [ "$1" = compile ]; then
    echo "== agent_compiler (write)"; py -B scripts/agent_compiler.py $A --target all --report planning/hub-orchestration/compile-report.json | tail -1; echo "exit ${PIPESTATUS[0]}"
  fi
  echo "== agent_compiler --check"; py -B scripts/agent_compiler.py $A --target all --report planning/hub-orchestration/compile-report.json --check | tail -1; echo "exit ${PIPESTATUS[0]}"
  echo "== harness_parity_check"; py -B scripts/harness_parity_check.py $A --report planning/hub-orchestration/compile-report.json --allow-skip 2>&1 | tail -1; echo "exit ${PIPESTATUS[0]}"
  echo "== compiled copies equal the source"; for d in .claude .agents; do cmp skills/subagent-briefing/scripts/briefing_lib.py $d/skills/subagent-briefing/scripts/briefing_lib.py && echo "$d equal"; done
  echo "== validate_repo"; py -B scripts/validate_repo.py 2>&1 | tail -3; echo "exit ${PIPESTATUS[0]}"
  echo "== accept tlg961 (includes the whole suite)"; py -B $H/checks/accept.py tlg961 | tail -3; echo "exit ${PIPESTATUS[0]}"
  echo "== __pycache__ outside the pre-existing one"; find skills tests scripts .claude .agents -name __pycache__ -type d | grep -v "^skills/subagent-briefing/scripts/__pycache__$" | head -3
} > $OUT 2>&1
cat $OUT
