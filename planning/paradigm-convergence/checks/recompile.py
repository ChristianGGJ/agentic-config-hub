"""Evidence-keeping registration recompile for paradigm-convergence (amendment A-1, finding HUB-SEC-811 F9).

Usage: py planning/paradigm-convergence/checks/recompile.py STEP AGENT [AGENT ...] [--allow PATH ...] [--json]

STEP is the ledger name (e.g. ARC-812d). For each AGENT (agents/<name>.md) it runs a dry-run, collects
every pending write, refuses if any is outside --allow (when given), copies each existing target to
baseline/<STEP>/, takes a snapshot, compiles, and diffs the snapshot. Writes audits/<STEP>-dry-run.txt,
audits/<STEP>-snap-before.json and audits/<STEP>-diff.json. Exit 0 only when the compile wrote exactly
the dry-run list (plus this script's own evidence files) and git is unchanged.
The snapshot is taken before the dry-run (HUB-SEC-812 N7). This compares paths only; the content of
the registration is checked by the compiler's --check, which validate_repo.py runs.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
BASE = os.path.join(ROOT, "planning", "paradigm-convergence")
REPORT = "planning/hub-orchestration/compile-report.json"
SNAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snap.py")


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def compiler(agent, dry):
    cmd = [sys.executable, "-I", "scripts/agent_compiler.py", "--agent", "agents/%s.md" % agent,
           "--target", "all", "--report", REPORT]
    return run(cmd + (["--dry-run"] if dry else []))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("step")
    ap.add_argument("agents", nargs="+")
    ap.add_argument("--allow", action="append", default=[], help="path prefix a write may target")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    aud = os.path.join(BASE, "audits")
    before = os.path.join(aud, a.step + "-snap-before.json")
    run([sys.executable, "-I", SNAP, "take", before])  # first, so every later write is observed (N7)
    log, pending = [], set()
    for agent in a.agents:
        code, out = compiler(agent, True)
        log.append("$ dry-run %s (exit %d)\n%s" % (agent, code, out))
        pending.update(m.group(1) for m in re.finditer(r"\[WOULD-WRITE\] (\S+):", out))
        if code != 0:
            print("dry-run failed for %s" % agent)
            return 1
    with open(os.path.join(aud, a.step + "-dry-run.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(log))
    outside = sorted(p for p in pending if a.allow and not any(p.startswith(x) for x in a.allow))
    if outside:
        print("REFUSED: pending writes outside --allow: %s" % ", ".join(outside))
        return 1
    bdir = os.path.join(BASE, "baseline", a.step)
    for p in sorted(pending):
        src = os.path.join(ROOT, p)
        if os.path.isfile(src):
            dst = os.path.join(bdir, p)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
    for agent in a.agents:
        code, out = compiler(agent, False)
        if code != 0:
            print("compile failed for %s:\n%s" % (agent, out[-400:]))
            return 1
    _, diff_out = run([sys.executable, "-I", SNAP, "diff", before])
    diff = json.loads(diff_out)
    touched = set(diff.get("touched", []))
    rel = lambda x: os.path.relpath(x, ROOT).replace("\\", "/")
    own = {rel(before), rel(os.path.join(aud, a.step + "-dry-run.txt"))}
    own.update(rel(os.path.join(bdir, p)) for p in pending if os.path.isfile(os.path.join(bdir, p)))
    extra = sorted(touched - pending - own)
    missing = sorted(pending - touched)
    result = {"step": a.step, "git_unchanged": diff.get("git_unchanged"), "pending": sorted(pending),
              "touched": sorted(touched), "extra": extra, "missing": missing}
    with open(os.path.join(aud, a.step + "-diff.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=1)
    ok = bool(diff.get("git_unchanged")) and not extra and not missing
    if a.json:
        print(json.dumps(dict(result, ok=ok), indent=1))
    else:
        print("%s: %d pending, %d touched, extra=%s, missing=%s, git_unchanged=%s -> %s"
              % (a.step, len(pending), len(touched), extra or "none", missing or "none",
                 diff.get("git_unchanged"), "PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
