"""Parent verification of one interactive child return (spawn-contract section 7). Run from the hub root.

Usage: verify_return.py ITEM ROLE AGENT_ID SNAPSHOT_BEFORE --snapshot-sha256 HASH --dod A1,A2 --scope PATH [--scope PATH ...]
       [--phase N]
       [--accept "py planning/paradigm-convergence/checks/ITEM.py"] [--json]

Extracts the child's hand-back text from the session's subagent transcript into audits/ITEM-report.md,
validates its envelope bound to role, item, phase 4 and the dod rows, compares git state and derives the
touched files against SNAPSHOT_BEFORE, and re-runs the acceptance command. Writes audits/ITEM-evidence.md.
Exit 0 only when git is unchanged, every touched file is a scope path or one of the files of ITEM under
planning/paradigm-convergence/audits/, the envelope validates and the acceptance command exits 0. Stdlib only.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import tempfile

BASE = os.path.join("planning", "paradigm-convergence")
AUD = os.path.join(BASE, "audits")
SNAP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snap.py")
TRANSCRIPTS = os.path.join(os.path.expanduser("~"), ".claude", "projects",
                           "C--Users-Chris-Documents---IA-Proyects-Git-agentic-config-hub",
                           os.environ.get("PC_SESSION", "7bb9703b-4669-45ec-bd9e-25c2512285ae"), "subagents")


def run(cmd):
    # A-W4-3 (SEC843-02): a fresh empty bytecode cache outside the tree, so a child's planted
    # __pycache__/*.pyc is never read by the parent's re-runs.
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPYCACHEPREFIX=tempfile.mkdtemp(prefix="vr-pyc-"))
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env, shell=isinstance(cmd, str))
    return proc.returncode, proc.stdout.decode("utf-8", "replace")


def outside_scope(touched, scope, item, snapshot=None, suffix=""):
    """Touched paths a child must not have written. Exempt by exact name only: the before-snapshot
    given (its sha256 is checked separately), and audits/<item>-report<suffix>.md and
    audits/<item>-evidence<suffix>.md, the two files this script writes. Bytecode is exempt only as a
    .pyc file inside a __pycache__ path segment, and the re-runs never read it (run()). Everything else
    is flagged: other audits/ files, manifests, checks/, specs/, baselines (A-W4-1, A-W4-2, A-W4-3)."""
    aud = BASE.replace("\\", "/") + "/audits/" + item
    own = {aud + "-report" + suffix + ".md", aud + "-evidence" + suffix + ".md"}
    if snapshot:
        own.add(snapshot.replace("\\", "/"))
    out = []
    for p in touched:
        parts = p.split("/")
        pyc = "__pycache__" in parts[:-1] and p.endswith(".pyc")
        if p in scope or p in own or pyc:
            continue
        out.append(p)
    return out


def snapshot_ok(path, expected):
    """True only when the before-snapshot exists and its sha256 equals the hash the parent recorded in
    its own context when it took the snapshot (A-W4-3, SEC843-01)."""
    try:
        with open(path, "rb") as fh:
            return hashlib.sha256(fh.read()).hexdigest() == expected.lower()
    except OSError:
        return False


def handback(agent_id):
    path = os.path.join(TRANSCRIPTS, "agent-%s.jsonl" % agent_id)
    text, tools, first = None, 0, None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            d = json.loads(line)
            if first is None and (d.get("message") or {}).get("role") == "user":
                c = d["message"]["content"]
                first = c if isinstance(c, str) else "".join(b.get("text", "") for b in c if b.get("type") == "text")
            content = (d.get("message") or {}).get("content")
            if isinstance(content, list):
                for b in content:
                    if b.get("type") == "tool_use":
                        tools += 1
                        if b.get("name") == "SubagentHandback":
                            text = b["input"]["message"]
    return text, tools, first


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("item")
    ap.add_argument("role")
    ap.add_argument("agent_id")
    ap.add_argument("snapshot")
    ap.add_argument("--snapshot-sha256", required=True,
                    help="sha256 of SNAPSHOT_BEFORE as recorded by the parent when it took it")
    ap.add_argument("--phase", type=int, default=4, help="phase the child was briefed for (default 4)")
    ap.add_argument("--dod", required=True)
    ap.add_argument("--scope", action="append", default=[])
    ap.add_argument("--accept", default=None)
    ap.add_argument("--suffix", default="", help="cycle suffix for brief/report/evidence names, e.g. -c2")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if not snapshot_ok(a.snapshot, a.snapshot_sha256):
        print("REFUSED: the before-snapshot is missing or its sha256 differs from the recorded hash")
        return 1
    accept = a.accept or "py %s" % os.path.join(BASE, "checks", a.item + ".py").replace("\\", "/")

    text, tools, sent = handback(a.agent_id)
    brief_path = os.path.join(AUD, a.item + "-brief" + a.suffix + ".md")
    with open(brief_path, encoding="utf-8") as fh:
        brief = fh.read()
    prompt_same = sent is not None and sent.strip() == brief.strip()
    report = os.path.join(AUD, a.item + "-report" + a.suffix + ".md")
    if text is not None:
        with open(report, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
    env_code, env_out = (run([sys.executable, "-I", "skills/subagent-briefing/scripts/handoff_envelope_validator.py",
                              report, "--expect-phase", str(a.phase), "--expect-producer", a.role,
                              "--expect-work-item", a.item, "--expect-dod-rows", a.dod])
                         if text is not None else (9, "no hand-back found"))
    snap_code, snap_out = run([sys.executable, "-I", SNAP, "diff", a.snapshot])
    try:
        touched = json.loads(snap_out).get("touched", [])
    except ValueError:
        touched = ["<unparsed>"]
    outside = outside_scope(touched, a.scope, a.item, a.snapshot, a.suffix)
    acc_code, acc_out = run(accept)
    ok = prompt_same and env_code == 0 and snap_code == 0 and not outside and acc_code == 0
    lines = ["# %s - parent evidence" % a.item, "",
             "- prompt sent identical to the audited brief: %s" % prompt_same,
             "- child tool calls (transcript tool_use entries): %d" % tools,
             "- envelope validator exit: %d" % env_code,
             "- git unchanged: %s (snap exit %d)" % (snap_code == 0, snap_code),
             "- touched files: %s" % (", ".join(touched) or "none"),
             "- touched outside scope: %s" % (", ".join(outside) or "none"),
             "- acceptance `%s` exit: %d" % (accept, acc_code),
             "- RESULT: %s" % ("PASS" if ok else "FAIL"), "",
             "## Envelope validator", "", "```", env_out.strip(), "```", "",
             "## Acceptance re-run", "", "```", acc_out.strip(), "```", ""]
    with open(os.path.join(AUD, a.item + "-evidence" + a.suffix + ".md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    if a.json:
        print(json.dumps({"item": a.item, "pass": ok, "tools": tools, "prompt_same": prompt_same, "envelope": env_code,
                          "git_unchanged": snap_code == 0, "touched": touched, "outside": outside,
                          "acceptance": acc_code}, indent=1))
    else:
        print("\n".join(lines[:9]))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
