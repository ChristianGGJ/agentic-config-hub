"""Extract a headless child's run: init tools, turns, result text and the last fenced json envelope.

Usage: extract_run.py ITEM   (from the hub root). Writes audits/ITEM-report.md and audits/ITEM-envelope.json,
prints a one-screen summary. Stdlib only.
"""
import json
import os
import re
import sys

A = os.path.join("planning", "hub-briefing-dotfiles", "audits")


def main():
    item = sys.argv[1]
    tools, result, turns, cost, is_error = None, None, None, None, None
    with open(os.path.join(A, item + "-run.jsonl"), encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except ValueError:
                continue
            if ev.get("type") == "system" and ev.get("subtype") == "init":
                tools = ev.get("tools")
            if ev.get("type") == "result":
                result = ev.get("result") or ""
                turns = ev.get("num_turns")
                cost = ev.get("total_cost_usd")
                is_error = ev.get("is_error")
    if result is None:
        print("NO RESULT EVENT")
        return 1
    with open(os.path.join(A, item + "-report.md"), "w", encoding="utf-8") as fh:
        fh.write(result)
    blocks = re.findall(r"```json\s*\n(.*?)\n```", result, re.S)
    env = None
    for b in reversed(blocks):
        try:
            env = json.loads(b)
            break
        except ValueError:
            continue
    if env is not None:
        with open(os.path.join(A, item + "-envelope.json"), "w", encoding="utf-8") as fh:
            json.dump(env, fh, indent=1)
    print(json.dumps({"item": item, "init_tools": tools, "num_turns": turns, "cost_usd": cost,
                      "is_error": is_error, "result_chars": len(result), "envelope_found": env is not None,
                      "exit_condition": (env or {}).get("exit_condition_fired"),
                      "files_written": (env or {}).get("files_written")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
