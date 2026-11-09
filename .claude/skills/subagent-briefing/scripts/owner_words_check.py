#!/usr/bin/env python3
"""Check that every owner quote in section 0 of each work-item spec is on the owner's record.

The record is the table of the section whose heading contains "words of record" in a file; each
row's last cell holds the owner's words in double quotes. For every *.md in the specs directory,
section 0 (Original request) must yield at least one owner quote and every quote must equal an
entry on record. Reads only. Python 3.8+, standard library only.

Exit codes: 0 all hold, 1 a spec fails, 2 usage or input error.
"""
import argparse
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import briefing_lib as lib  # noqa: E402


def record_words(path):
    """The set of words on record, or None when the record section is absent."""
    text = lib.read_text(path)
    found = lib.headings(text)
    for i, match in enumerate(found):
        if "words of record" not in match.group(2).lower():
            continue
        end = len(text)
        for nxt in found[i + 1:]:
            if len(nxt.group(1)) <= len(match.group(1)):
                end = nxt.start()
                break
        body = text[match.end():end]
        words = set()
        for line in body.splitlines():
            cell = re.match(r'^\|.*\|\s*"(.*)"\s*\|\s*$', line)
            if cell:
                words.add(cell.group(1))
        return words
    return None


def check(record, specs_dir, heading="0. Original request"):
    rows, ok = [], True
    for spec in sorted(glob.glob(os.path.join(specs_dir, "*.md"))):
        name = os.path.basename(spec)
        section = lib.find_section(lib.read_text(spec), heading)
        quotes = lib.owner_quotes(section) if section else []
        if not quotes:
            rows.append({"spec": name, "quote": "<no owner quote in section 0>", "on_record": False})
            ok = False
        for quote in quotes:
            hit = quote in record
            ok = ok and hit
            rows.append({"spec": name, "quote": lib.ascii_safe(quote[:60]), "on_record": hit})
    return ok, rows


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check section 0 owner quotes of specs against the words of record.")
    ap.add_argument("--record", required=True, help="file with a 'words of record' section holding a table")
    ap.add_argument("--specs", required=True, help="directory of work-item specs (*.md)")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    args = ap.parse_args(argv)
    if not os.path.isfile(args.record) or not os.path.isdir(args.specs):
        print("owner_words_check: --record must be a file and --specs a directory", file=sys.stderr)
        return 2
    record = record_words(args.record)
    if not record:
        print("owner_words_check: no 'words of record' table with quoted rows in %s" % args.record,
              file=sys.stderr)
        return 2
    ok, rows = check(record, args.specs)
    if not rows:
        print("owner_words_check: no *.md spec in %s" % args.specs, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"pass": ok, "records": len(record), "rows": rows}, indent=1))
    else:
        for row in rows:
            print("%s %s: %s" % ("PASS" if row["on_record"] else "FAIL", row["spec"], row["quote"]))
        print("RESULT: %s (%d words of record)" % ("PASS" if ok else "FAIL", len(record)))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
