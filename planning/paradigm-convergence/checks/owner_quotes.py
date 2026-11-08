"""Check that every owner quote in a section 0 of this engagement's specs appears verbatim in the
manifest's "Owner's words of record" table (decision D-SEC811, finding HUB-SEC-811 F4).

Usage: py planning/paradigm-convergence/checks/owner_quotes.py [--json]
Exit 0 when every spec has at least one owner quote and every quote is on record; 1 otherwise.
A section 0 with no quote fails (HUB-SEC-812 N5). Reads only.
"""
import argparse
import glob
import json
import os
import re
import sys

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def quotes(s0):
    """Owner quotes in a section 0, in either form: the one-line form used by this engagement's specs
    (`> date, channel: "words"`) or the template's form (`> words` followed by `> - date, channel`)."""
    found = []
    for line in s0.splitlines():
        if not line.startswith("> "):
            continue
        body = line[2:].strip()
        if not body or body.startswith("- "):
            continue
        m = re.match(r'^[^"]*: "(.*)"$', body)
        found.append(m.group(1) if m else body.strip('"'))
    return found


def section0(text):
    m = re.search(r"^## 0\. Original request\n(.*?)(?=^## )", text, re.M | re.S)
    return m.group(1) if m else None


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args()
    manifest = open(os.path.join(BASE, "manifest.md"), encoding="utf-8").read()
    rec = re.search(r"^## 0a\. Owner's words of record.*?\n(.*?)(?=^## )", manifest, re.M | re.S)
    record = set(re.findall(r'^\|[^|]*\|[^|]*\| "(.*)" \|$', rec.group(1), re.M)) if rec else set()
    rows, ok = [], bool(record)
    for spec in sorted(glob.glob(os.path.join(BASE, "specs", "*.md"))):
        s0 = section0(open(spec, encoding="utf-8").read().replace("\r\n", "\n"))
        if s0 is None:
            rows.append({"spec": os.path.basename(spec), "quote": None, "on_record": False})
            ok = False
            continue
        found = quotes(s0)
        if not found:
            rows.append({"spec": os.path.basename(spec), "quote": "<no owner quote in section 0>", "on_record": False})
            ok = False
        for q in found:
            hit = q in record
            ok = ok and hit
            rows.append({"spec": os.path.basename(spec), "quote": q[:60], "on_record": hit})
    if args.json:
        print(json.dumps({"pass": ok, "records": len(record), "rows": rows}, indent=1))
    else:
        for r in rows:
            print("%s %s: %s" % ("PASS" if r["on_record"] else "FAIL", r["spec"], r["quote"]))
        print("RESULT: %s (%d words of record)" % ("PASS" if ok else "FAIL", len(record)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
