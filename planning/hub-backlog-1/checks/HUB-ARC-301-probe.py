"""HUB-ARC-301 probe: the hub's real registration survives a line-ending rewrite of the working tree.

Run from the hub root: py planning/hub-backlog-1/checks/HUB-ARC-301-probe.py
Copies agents/, skills/, .claude/, .agents/ and the hub compile report into a scratch root, rewrites every text file
to LF and then to CRLF (what checkouts with different core.autocrlf settings do), and after each rewrite runs the hub
compiler with --check and a compile: --check must be clean and the compile must write nothing. Stdlib only; the
hub's own tree is never written.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

HUB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
REPORT = os.path.join("planning", "hub-orchestration", "compile-report.json")


def convert(top, mode):
    for base, _, files in os.walk(top):
        for name in files:
            path = os.path.join(base, name)
            data = open(path, "rb").read()
            if b"\x00" in data:
                continue
            lf = data.replace(b"\r\n", b"\n")
            open(path, "wb").write(lf.replace(b"\n", b"\r\n") if mode == "crlf" else lf)


def tree(top):
    found = {}
    for base, _, files in os.walk(top):
        for name in files:
            path = os.path.join(base, name)
            found[os.path.relpath(path, top)] = hashlib.sha256(open(path, "rb").read()).hexdigest()
    return found


def main():
    tmp = tempfile.mkdtemp(prefix="hub-arc-301-")
    root = os.path.join(tmp, "hub")
    try:
        for d in ("agents", "skills", ".claude", ".agents"):
            shutil.copytree(os.path.join(HUB, d), os.path.join(root, d), ignore=shutil.ignore_patterns("__pycache__"))
        os.makedirs(os.path.dirname(os.path.join(root, REPORT)))
        shutil.copy(os.path.join(HUB, REPORT), os.path.join(root, REPORT))
        sources = sorted(os.path.join(root, "agents", n) for n in os.listdir(os.path.join(root, "agents"))
                         if n.startswith("cs-") and n.endswith(".md"))
        args = [sys.executable, "-B", os.path.join(HUB, "scripts", "agent_compiler.py")]
        for s in sources:
            args += ["--agent", s]
        args += ["--target", "all", "--root", root, "--skills-dir", os.path.join(root, "skills"),
                 "--report", os.path.join(root, REPORT), "--json"]
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
        ok = True
        for mode in ("lf", "crlf"):
            for d in ("agents", "skills", ".claude", ".agents", "planning"):
                convert(os.path.join(root, d), mode)
            p = subprocess.run(args + ["--check"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
            chk = json.loads(p.stdout.decode("utf-8"))
            before = tree(root)
            q = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
            res = json.loads(q.stdout.decode("utf-8"))
            changed = sorted(k for k, v in tree(root).items() if before.get(k) != v)
            # SEC301-13: the second reader of the report, the parity check, must agree too (rule P7 included)
            par = [sys.executable, "-B", os.path.join(HUB, "scripts", "harness_parity_check.py")]
            for s in sources:
                par += ["--agent", s]
            par += ["--root", root, "--skills-dir", os.path.join(root, "skills"), "--report", os.path.join(root, REPORT),
                    "--allow-skip"]
            r = subprocess.run(par, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
            ptext = r.stdout.decode("ascii", "replace")
            p7 = [l for l in ptext.splitlines() if "[FAIL] P7" in l]
            good = p.returncode == 0 and not chk["drift"] and q.returncode == 0 and not changed and r.returncode == 0 and not p7
            ok = ok and good
            print("%s rewrite: --check exit %d drift %s; compile exit %d errors %s; files written %s; parity exit %d, "
                  "P7 failures %d -> %s" % (mode.upper(), p.returncode, [d["path"] for d in chk["drift"]][:4], q.returncode,
                                            [e["code"] for e in res["errors"]][:4], changed[:4], r.returncode, len(p7),
                                            "PASS" if good else "FAIL"))
        print("HUB-ARC-301 probe: %s" % ("PASS" if ok else "FAIL"))
        return 0 if ok else 1
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
