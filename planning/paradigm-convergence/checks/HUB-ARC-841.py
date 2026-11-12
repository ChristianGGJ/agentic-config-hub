"""Acceptance check for HUB-ARC-841 (paradigm-convergence W4). Exit 0 only when A1..A4 hold.

Usage: py planning/paradigm-convergence/checks/HUB-ARC-841.py [--json]
Reads standards/ecosystem-standard.md and runs validate_repo.py. Nothing is written.
"""
import argparse
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
STD = os.path.join(ROOT, "standards", "ecosystem-standard.md")
FILES = ("`MANIFEST.md`", "`HANDOFF.md`", "`context/operating-envelope.md`", "`context/work-classes.md`")
ASSETS = ("operating-envelope-template.md", "ecosystem-manifest-template.md",
          "ecosystem-handoff-template.md", "work-classes-pack-template.md")
CLASSES = ("**S**", "**M**", "**L**", "**IRREVERSIBLE**")
LAYERS = ("Conformance", "Independent verdict", "Observation")


def flat(text):
    return " ".join(text.split())


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    raw = open(STD, "rb").read() if os.path.exists(STD) else b""
    t = raw.decode("utf-8", "replace").replace("\r\n", "\n")
    f = flat(t)
    a1 = bool(t) and all(x in t for x in FILES + ASSETS + CLASSES + LAYERS) and "L1 -> S# -> A#" in f
    res = [("A1", a1, "the four files, four asset templates, intent chain, four classes, three layers of done")]
    a2 = ("`ecosystems/<project-name>/`" in t and "`agentic/`" in t and "under `context/`" in f
          and "next engagement" in f and "never the default" in f)
    res.append(("A2", a2, "both layouts; packs under context/; harness-native promotion is the next engagement, never the default"))
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    v = subprocess.call([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")], cwd=ROOT,
                        env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ascii_ok = bool(raw) and all(b < 128 for b in raw)
    res.append(("A3", ascii_ok and "| 1.0.0 |" in t and v == 0,
                "ASCII %s; Change Log 1.0.0; validate_repo.py exit %d" % (ascii_ok, v)))
    cl = os.path.join(ROOT, "standards", "CLAUDE.md")
    bl = os.path.join(ROOT, "planning", "paradigm-convergence", "baseline-w4", "standards", "CLAUDE.md")
    c = open(cl, "rb").read().decode("utf-8").replace("\r\n", "\n")
    b = open(bl, "rb").read().decode("utf-8").replace("\r\n", "\n")
    keep = lambda s: [ln for ln in s.split("\n") if "ecosystem-standard.md" not in ln and not ln.startswith("**Standards Count:**")]
    res.append(("A4", "7. **ecosystem-standard.md**" in c and "**Standards Count:** 7 standards" in c and keep(c) == keep(b),
                "standards/CLAUDE.md lists the standard and counts 7; nothing else changed"))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-ARC-841", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
