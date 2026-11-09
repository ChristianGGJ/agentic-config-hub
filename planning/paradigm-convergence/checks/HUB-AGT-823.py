"""Acceptance check for HUB-AGT-823 (paradigm-convergence W2, amendment A-W2-2). Exit 0 only when A1..A8 hold.

Usage: py planning/paradigm-convergence/checks/HUB-AGT-823.py [--child] [--json]
--child skips A8 (validate_repo.py depends on the registration the parent recompiles; D-ESC-1).
HTML comments stripped, whitespace collapsed; phrases searched in one sentence of the named section.
Nothing in the repository is written.
"""
import argparse
import json
import os
import re
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PC = os.path.join(ROOT, "planning", "paradigm-convergence")
AUD = os.path.join(ROOT, "agents", "cs-agent-security-auditor.md")
TOOL = os.path.join(ROOT, "agents", "cs-tooling-engineer.md")
TPL = os.path.join(ROOT, "templates", "work-item-spec.md")
BASE = os.path.join(PC, "baseline-w2b")
LOOP = os.path.join(ROOT, "skills", "agentic-system-architect", "scripts", "loop_auditor.py")
SPAN = re.compile(r"`([^`\n]+)`")


def load(path):
    raw = open(path, "rb").read()
    return raw, re.sub(r"<!--.*?-->", "", raw.decode("utf-8").replace("\r\n", "\n"), flags=re.S)


def section(text, heading):
    m = re.search(r"^(#{2,4}) %s\s*\n(.*?)(?=^#{2} |\Z)" % re.escape(heading), text, re.M | re.S)
    return " ".join(m.group(2).split()) if m else ""


def sentences(text):
    return re.split(r"(?<=[.;])\s+(?=[A-Z0-9*`(])", text)


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else None


def non_ascii(raw):
    return set(ln for ln in raw.splitlines() if any(b > 127 for b in ln))


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.call(cmd, cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def new_spans(cur, base):
    old = set(base.splitlines())
    spans = []
    for line in cur.splitlines():
        if line not in old:
            spans.extend(SPAN.findall(line))
    old_spans = set(SPAN.findall(base))
    return [s for s in spans if s not in old_spans]


def ident(span):
    # literal tokens; `child` and `parent (dispatch)` are the runner tokens of contract 1.4.1 (HUB-AGT-824)
    return (any(ch in span for ch in "_/.-<>") or span.upper() == span
            or span in ("done", "exited", "none", "child", "parent (dispatch)"))


def drop_observation_row(text):
    # the section 3 Observation row was changed later by HUB-AGT-824 (amendment A-W2-3, approved);
    # every other byte of sections 0-6 stays pinned to baseline-w2b
    return "\n".join(ln for ln in (text or "").split("\n")
                     if not (ln.startswith("| Observation | ") and not ln.startswith("| Observation | Value |"))
                     # W3 (gate 3, HUB-AGT-831) adds two header rows; dropped from both sides
                     and not ln.startswith(("| Work class | ", "| Delegation reason | ")))


def part(text, start, end):
    i = text.find(start)
    j = text.find(end, i + 1) if end else len(text)
    return text[i:j] if i != -1 and j != -1 else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--child", action="store_true", help="skip the registration-dependent row (A8)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    raw_u, u = load(AUD)
    raw_bu, bu = load(os.path.join(BASE, "agents", "cs-agent-security-auditor.md"))
    raw_t, t = load(TOOL)
    raw_bt, bt = load(os.path.join(BASE, "agents", "cs-tooling-engineer.md"))
    raw_p, p = load(TPL)
    raw_bp, bp = load(os.path.join(BASE, "templates", "work-item-spec.md"))
    res = []
    oc = section(u, "Output Contract")
    ocs = sentences(oc)
    res.append(("A1", any("NOT PROVIDED" in s or "evidence.md" in s for s in ocs)
                and "audits/<item>-evidence.md" in oc and "D-HASH-1" in oc
                and any("evidence.md" in s and "never" in s and "verdict" in s for s in ocs),
                "auditor Output Contract: NOT PROVIDED hashes go to audits/<item>-evidence.md, never into the verdict (D-HASH-1)"))
    res.append(("A2", any("section 7" in s and "final verdict" in s and "D-CLOSE-1" in s for s in ocs),
                "auditor Output Contract: the wave's final verdict reads every section 7 (D-CLOSE-1)"))
    rows = [ln for ln in t.splitlines() if ln.startswith("| `success_predicate` |")]
    sp = " ".join(rows[0].split()) if rows else ""
    res.append(("A3", "checks_run" in sp and "D-OBS-1" in sp,
                "tooling engineer success_predicate: the child runs the observation and lists it in checks_run (D-OBS-1)"))
    c7 = part(p, "## 7. Closure", None) or ""
    c7f = " ".join(c7.split())
    same06 = drop_observation_row(part(p, "", "## 7. Closure")) == drop_observation_row(part(bp, "", "## 7. Closure"))
    res.append(("A4", "Filled when the item closes" not in c7f and "done" in c7f and "final verdict" in c7f and same06,
                "template section 7: filled at done, before the final verdict; sections 0-6 byte for byte"))
    l_u = run([sys.executable, "-I", LOOP, AUD, "--min-score", "90"])
    l_t = run([sys.executable, "-I", LOOP, TOOL, "--min-score", "90"])
    kept = ("staleness" in oc and "not coverage" in oc and "observation" in sp and "real input" in sp
            and "exited" in c7f and "lasting home" in c7f)
    res.append(("A5", l_u == 0 and l_t == 0 and frontmatter(u) == frontmatter(bu) and frontmatter(t) == frontmatter(bt)
                and non_ascii(raw_u) <= non_ascii(raw_bu) and non_ascii(raw_t) <= non_ascii(raw_bt)
                and non_ascii(raw_p) <= non_ascii(raw_bp) and kept,
                "loop_auditor >= 90 (%d, %d); frontmatters unchanged; no new non-ASCII line; W1/W2 clauses kept" % (l_u, l_t)))
    bad = [s for cur, base in ((u, bu), (t, bt), (p, bp)) for s in new_spans(cur, base) if not ident(s)]
    res.append(("A6", not bad, "new backtick spans are identifiers, paths or literal tokens (SEC822-06); ordinary words: %s"
                % (", ".join(sorted(set(bad))) or "none")))
    a821 = run([sys.executable, "-I", os.path.join(PC, "checks", "HUB-AGT-821.py"), "--child"])
    a822 = run([sys.executable, "-I", os.path.join(PC, "checks", "HUB-AGT-822.py"), "--child"])
    res.append(("A7", a821 == 0 and a822 == 0, "earlier checks still pass: HUB-AGT-821 --child %d, HUB-AGT-822 --child %d" % (a821, a822)))
    if args.child:
        res.append(("A8", True, "skipped in --child mode"))
    else:
        v = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "validate_repo.py")])
        res.append(("A8", v == 0, "validate_repo.py exit 0 (%d)" % v))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-AGT-823", "pass": ok,
                          "rows": [{"id": i, "pass": q, "what": w} for i, q, w in res]}, indent=1))
    else:
        for i, q, w in res:
            print("%s %s - %s" % (i, "PASS" if q else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
