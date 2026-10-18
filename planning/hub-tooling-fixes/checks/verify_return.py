"""Parent verification of one headless child return (spawn-contract section 7). Run from the hub root.

Usage: verify_return.py ITEM ROLE PHASE SNAPSHOT_BEFORE [--dod A1,A2] [--scope-extra PATH ...]

Writes audits/ITEM-report.md (the child's result text) and audits/ITEM-evidence.md (init tools,
turns, snapshot comparison, envelope validation, the parent's acceptance re-run). Exit 0 only when
git is unchanged, every touched file is a scope row of the spec or a parent file, the envelope validates and the
acceptance command exits 0. Stdlib only.
"""
import argparse
import json
import os
import re
import subprocess
import sys

BASE = os.path.join("planning", "hub-tooling-fixes")
AUD = os.path.join(BASE, "audits")
CFG = os.path.join("skills", "subagent-briefing", "assets", "briefing-config.hub.json")
SNAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snap.py")


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    return proc.returncode, proc.stdout.decode("utf-8", "replace")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("item")
    ap.add_argument("role")
    ap.add_argument("phase")
    ap.add_argument("snapshot")
    ap.add_argument("--dod", default="")
    ap.add_argument("--parent-wrote", action="append", default=[],
                    help="a hub-relative path the parent wrote during the run (attributed, not flagged)")
    ap.add_argument("--concurrent", action="append", default=[],
                    help="a work item that ran in parallel; touched paths in its spec scope are attributed to it")
    ap.add_argument("--json", action="store_true", help="print the summary as JSON")
    a = ap.parse_args()
    init, result = {}, {}
    with open(os.path.join(AUD, a.item + "-run.jsonl"), encoding="utf-8") as handle:
        for line in handle:
            d = json.loads(line)
            if d.get("type") == "system" and d.get("subtype") == "init":
                init = d
            if d.get("type") == "result":
                result = d
    report = os.path.join(AUD, a.item + "-report.md")
    with open(report, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(result.get("result", ""))
    with open(os.path.join(BASE, "specs", a.item + ".md"), encoding="utf-8") as handle:
        spec = handle.read()
    line = [l for l in spec.split("\n") if l.startswith("**Files written by the owner:**")][0]
    scope = set(t for t in re.findall(r"`([^`]+)`", line))
    code_s, snap = run([sys.executable, SNAP, "diff", a.snapshot])
    snapd = json.loads(snap[snap.index("{"):])
    # hub plane: every touched path is either a scope row of the spec, the parent's own file, or flagged
    own = set(BASE.replace(os.sep, "/") + "/audits/" + a.item + suffix
              for suffix in ("-run.jsonl", "-run.stderr", "-report.md", "-evidence.md"))
    own.add(os.path.relpath(a.snapshot).replace(os.sep, "/"))
    own.update(p.replace(os.sep, "/") for p in a.parent_wrote)
    sibling = set()
    for other in a.concurrent:
        with open(os.path.join(BASE, "specs", other + ".md"), encoding="utf-8") as handle:
            for spec_line in handle:
                if spec_line.startswith("**Files written by the owner:**"):
                    sibling.update(re.findall(r"`([^`]+)`", spec_line))
    for other in a.concurrent:  # a sibling's own run files are its parent's records, not this child's
        own.update(BASE.replace(os.sep, "/") + "/audits/" + other + suffix
                   for suffix in ("-run.jsonl", "-run.stderr", "-report.md", "-evidence.md"))
    touched_eco = sorted(p for p in snapd["touched"] if p in scope)
    attributed = sorted(p for p in snapd["touched"] if p not in scope and p in own)
    concurrent = sorted(p for p in snapd["touched"] if p not in scope and p not in own and p in sibling)
    outside = sorted(p for p in snapd["touched"] if p not in scope and p not in own and p not in sibling)
    cmd =[sys.executable, os.path.join("skills", "subagent-briefing", "scripts", "handoff_envelope_validator.py"),
           "--config", CFG, "--root", ".", "--expect-phase", a.phase, "--expect-producer", a.role,
           "--expect-work-item", a.item]
    if a.dod:
        cmd += ["--expect-dod-rows", a.dod]
    code_e, env_out = run(cmd + [report])
    check = os.path.join(BASE, "checks", a.item + ".py")
    if os.path.isfile(check):
        code_a, acc_out = run([sys.executable, check])
    else:  # audit item: snapshot unchanged + valid envelope + cited findings, read by the parent
        code_a, acc_out = 0, "no acceptance script: audit item (spawn-contract section 7, audit items)"
    summary = {"item": a.item, "init_tools": init.get("tools"), "mcp": init.get("mcp_servers"),
               "model": init.get("model"), "num_turns": result.get("num_turns"),
               "cost_usd": result.get("total_cost_usd"), "git_unchanged": snapd["git_unchanged"],
               "touched_in_scope": touched_eco,
               "touched_attributed_to_parent": attributed,
               "touched_in_concurrent_items_scope": concurrent,
               "touched_outside_scope": outside,
               "envelope_exit": code_e, "acceptance_exit": code_a}
    with open(os.path.join(AUD, a.item + "-evidence.md"), "w", encoding="utf-8", newline="\n") as handle:
        handle.write("# %s - parent verification evidence\n\n```json\n%s\n```\n\n" % (a.item, json.dumps(summary, indent=1)))
        handle.write("## Envelope validation\n\n```text\n%s\n```\n\n" % env_out.strip())
        handle.write("## Parent re-run of the acceptance command\n\n```text\n%s\n```\n" % acc_out.strip())
    ok = snapd["git_unchanged"] and not outside and code_e == 0 and code_a == 0
    print(json.dumps(summary, indent=1) if a.json else
          "%s git=%s outside=%s envelope=%d acceptance=%d turns=%s tools=%s\n%s\n%s" % (
              a.item, snapd["git_unchanged"], outside, code_e, code_a, result.get("num_turns"),
              init.get("tools"), env_out.strip().split("\n")[-1], acc_out.strip()))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
