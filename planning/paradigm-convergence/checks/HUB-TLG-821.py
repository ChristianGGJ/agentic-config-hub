"""Acceptance check for HUB-TLG-821 (paradigm-convergence W2, spec r3). Exit 0 only when A1..A10 hold.

Usage: py planning/paradigm-convergence/checks/HUB-TLG-821.py [--json]
Builds synthetic engagements with known values in a temp folder, runs the bench on them and on the
real corpus, and recomputes every engagement's verdict counts with an independent oracle (HUB-SEC-821
SEC821-01: the corpus writes verdict lines plain, in bold and in backticks). Writes nothing in the repo.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
BENCH = os.path.join(ROOT, "scripts", "friction_bench.py")
TEST = os.path.join(ROOT, "tests", "test_friction_bench.py")
METRICS = ["dispatches", "remediation_cycles", "child_turns", "cost_usd", "duration_s",
           "verdicts", "verdicts_unclassified", "items_without_verdict", "decisions", "escalations"]
KINDS = ("PASS_WITH_RISKS", "PASS", "FAIL")
NL = chr(10)


def run(cmd):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    return p.returncode, p.stdout, p.stderr


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline=NL) as fh:
        fh.write(text)


def result_line(turns, cost, ms):
    return json.dumps({"type": "result", "subtype": "success", "is_error": False,
                       "num_turns": turns, "total_cost_usd": cost, "duration_ms": ms})


def build(root):
    a = os.path.join(root, "eng-a")
    au = os.path.join(a, "audits")
    for name in ("HUB-AGT-001-brief.md", "HUB-AGT-001-brief-c2.md", "HUB-SEC-001-brief.md"):
        write(os.path.join(au, name), "brief" + NL)
    write(os.path.join(au, "HUB-AGT-001-run.jsonl"), '{"type":"system"}' + NL + result_line(10, 1.0, 1000) + NL)
    write(os.path.join(au, "HUB-SEC-001-run.jsonl"), result_line(5, 0.5, 2000) + NL)
    write(os.path.join(au, "HUB-SEC-001-verdict.md"), "x" + NL + "VERDICT: PASS_WITH_RISKS" + NL)
    write(os.path.join(au, "HUB-SEC-001-report.md"), "x" + NL + "VERDICT: PASS_WITH_RISKS" + NL)  # same item: once
    write(os.path.join(au, "HUB-SEC-002-report.md"), "VERDICT: PASS" + NL)
    write(os.path.join(au, "HUB-SEC-003-report.md"), "VERDICT: FAIL (2 findings)" + NL)
    write(os.path.join(au, "HUB-SEC-004-verdict.md"), "## 4" + NL + "**VERDICT: FAIL.**" + NL)  # bold
    write(os.path.join(au, "HUB-SEC-005-report.md"), "`VERDICT: PASS`" + NL)  # backticks
    write(os.path.join(au, "HUB-SEC-006-verdict.md"), "no verdict line here" + NL)  # falls back to the report
    write(os.path.join(au, "HUB-SEC-006-report.md"), "> VERDICT: PASS_WITH_RISKS" + NL)
    write(os.path.join(au, "HUB-SEC-007-report.md"), "VERDICT: INCONCLUSIVE" + NL)  # unclassified
    write(os.path.join(au, "HUB-SEC-008-report.md"), "nothing" + NL)  # item without verdict
    write(os.path.join(au, "HUB-AGT-001-evidence.md"), "VERDICT: PASS (0 finding(s))" + NL)  # not a verdict item
    write(os.path.join(au, "HUB-SEC-002-attach.md"), "VERDICT: PASS" + NL)  # an attachment
    write(os.path.join(a, "manifest.md"), "D-1 and D-2, again D-1. Row ESCALATED to the owner." + NL)
    os.makedirs(os.path.join(root, "eng-b"))
    c = os.path.join(root, "eng-c", "audits")
    write(os.path.join(c, "HUB-AGT-009-brief.md"), "brief" + NL)
    write(os.path.join(c, "HUB-AGT-009-run.jsonl"), '{"type":"system"}' + NL)  # no result line
    return a


def bench(planning, *extra):
    code, out, err = run([sys.executable, "-I", BENCH, "--planning", planning, "--json"] + list(extra))
    try:
        data = json.loads(out.decode("ascii"))
    except (ValueError, UnicodeDecodeError):
        data = None
    return code, data, out, err


def metrics_of(data, name):
    for e in (data or {}).get("engagements", []):
        if e.get("name") == name:
            return e.get("metrics", {})
    return {}


def oracle(eng_dir):
    """Independent recount: one verdict per SEC item and cycle; verdict file, else report; strip markup."""
    au = os.path.join(eng_dir, "audits")
    if not os.path.isdir(au):
        return None
    groups = {}
    for name in os.listdir(au):
        m = re.match(r"^(.*-SEC-\d+)(-c\d+)?-(verdict|report)\.md$", name)
        if m:
            groups.setdefault((m.group(1), m.group(2) or ""), {})[m.group(3)] = os.path.join(au, name)

    def first(path):
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                s = line.strip().lstrip("*`> ").strip()
                if s.startswith("VERDICT:"):
                    return s[len("VERDICT:"):].strip().lstrip("*` ")
        return None

    counts = {"PASS": 0, "PASS_WITH_RISKS": 0, "FAIL": 0}
    unclassified = without = 0
    for files in groups.values():
        line = first(files["verdict"]) if "verdict" in files else None
        if line is None and "report" in files:
            line = first(files["report"])
        if line is None:
            without += 1
            continue
        kind = next((k for k in KINDS if re.match(r"^%s\b" % k, line)), None)
        if kind is None:
            unclassified += 1
        else:
            counts[kind] += 1
    return {"items": len(groups), "verdicts": counts, "unclassified": unclassified, "without": without}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    res = []
    exists = os.path.isfile(BENCH)
    code_h, out_h, _ = run([sys.executable, "-I", BENCH, "--help"]) if exists else (9, b"", b"")
    res.append(("A1", exists and code_h == 0 and b"--json" in out_h, "scripts/friction_bench.py exists; --help exit 0 and names --json"))
    tmp = tempfile.mkdtemp(prefix="tlg821-")
    try:
        a = build(tmp)
        code, data, out, err = bench(tmp) if exists else (9, None, b"", b"")
        ma, mb = metrics_of(data, "eng-a"), metrics_of(data, "eng-b")
        expect_a = {"dispatches": 3, "remediation_cycles": 1, "child_turns": 15, "cost_usd": 1.5, "duration_s": 3.0,
                    "verdicts": {"PASS": 2, "PASS_WITH_RISKS": 2, "FAIL": 2}, "verdicts_unclassified": 1,
                    "items_without_verdict": 1, "decisions": 2, "escalations": 1}
        ok_a = code == 0 and all(ma.get(k) == v for k, v in expect_a.items())
        res.append(("A2", ok_a, "known engagement measured exactly, bold/backtick/quote/fallback included (exit %d; got %s)"
                    % (code, json.dumps(ma, sort_keys=True))))
        res.append(("A3", all(mb.get(k) == "n/a" for k in METRICS), "an engagement with no artifacts reports every metric n/a, never 0"))
        res.append(("A4", data is not None and "composite" not in json.dumps(data).lower() and "score" not in json.dumps(data).lower(),
                    "no composite score anywhere in the output"))
        skipped = json.dumps((data or {}).get("skipped", []))
        res.append(("A9", "eng-c" in skipped and "HUB-AGT-009-run.jsonl" in skipped,
                    "a run file without a result line is listed under skipped (SEC821-03)"))
        moved = False
        if ok_a:
            write(os.path.join(a, "audits", "HUB-AGT-002-brief.md"), "brief" + NL)
            write(os.path.join(a, "audits", "HUB-AGT-002-run.jsonl"), result_line(7, 0.25, 500) + NL)
            write(os.path.join(a, "audits", "HUB-SEC-009-report.md"), "**VERDICT: FAIL**" + NL)
            with open(os.path.join(a, "manifest.md"), "a", encoding="utf-8") as fh:
                fh.write("D-3 ESCALATED" + NL)
            m2 = metrics_of(bench(tmp)[1], "eng-a")
            up = (m2.get("dispatches") == 4 and m2.get("child_turns") == 22 and m2.get("cost_usd") == 1.75
                  and m2.get("duration_s") == 3.5 and (m2.get("verdicts") or {}).get("FAIL") == 3
                  and m2.get("decisions") == 3 and m2.get("escalations") == 2)
            os.remove(os.path.join(a, "audits", "HUB-AGT-001-brief-c2.md"))
            os.remove(os.path.join(a, "audits", "HUB-SEC-007-report.md"))
            m3 = metrics_of(bench(tmp)[1], "eng-a")
            down = m3.get("remediation_cycles") == 0 and m3.get("dispatches") == 3 and m3.get("verdicts_unclassified") == 0
            moved = up and down
        res.append(("A5", moved, "every metric moves up when artifacts are added and down when removed"))
        code_miss, _, err_miss = run([sys.executable, "-I", BENCH, "--planning", tmp, "--engagement", "no-such-eng", "--json"])
        res.append(("A10", code_miss == 2, "a requested engagement that does not exist exits 2 (SEC821-11; got %d)" % code_miss))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    planning = os.path.join(ROOT, "planning")
    code_r, data_r, out_r, err_r = bench(planning) if exists else (9, None, b"", b"")
    mismatches = []
    for name in sorted(os.listdir(planning)):
        if not os.path.isdir(os.path.join(planning, name)):
            continue
        o = oracle(os.path.join(planning, name))
        m = metrics_of(data_r, name)
        if o is None or o["items"] == 0:
            continue
        got = (m.get("verdicts"), m.get("verdicts_unclassified"), m.get("items_without_verdict"))
        want = (o["verdicts"], o["unclassified"], o["without"])
        if o["verdicts"] == {"PASS": 0, "PASS_WITH_RISKS": 0, "FAIL": 0} and o["unclassified"] == 0:
            want = ("n/a", o["unclassified"], o["without"])
        if got != want:
            mismatches.append("%s tool=%s oracle=%s" % (name, got, want))
    measured = [e for e in (data_r or {}).get("engagements", []) if isinstance(e.get("metrics", {}).get("child_turns"), (int, float))]
    ascii_ok = all(b < 128 for b in out_r + err_r)
    res.append(("A6", code_r == 0 and len(measured) >= 3 and ascii_ok and not mismatches,
                "real corpus: exit %d, %d measured, ASCII %s, verdict counts equal the independent oracle on every engagement (%s)"
                % (code_r, len(measured), ascii_ok, "; ".join(mismatches) or "no mismatch")))
    code_t, _, _ = run([sys.executable, "-B", "-m", "unittest", "tests.test_friction_bench"]) if os.path.isfile(TEST) else (9, b"", b"")
    code_l, out_l, _ = run([sys.executable, "-I", os.path.join(ROOT, "scripts", "script_contract_linter.py"), BENCH, TEST, "--strict"])
    findings = [ln for ln in out_l.decode("ascii", "replace").splitlines() if ln.strip().startswith(("ERROR", "WARNI"))]
    res.append(("A7", code_t == 0 and code_l == 0 and not findings,
                "tests green (%d); script contract --strict, zero findings (%d, %d)" % (code_t, code_l, len(findings))))
    code_u, _, _ = run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"])
    res.append(("A8", code_u == 0, "full suite green (%d)" % code_u))
    ok = all(r[1] for r in res)
    if args.json:
        print(json.dumps({"work_item": "HUB-TLG-821", "pass": ok,
                          "rows": [{"id": i, "pass": p, "what": w} for i, p, w in res]}, indent=1))
    else:
        for i, p, w in res:
            print("%s %s - %s" % (i, "PASS" if p else "FAIL", w))
        print("RESULT: %s" % ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
