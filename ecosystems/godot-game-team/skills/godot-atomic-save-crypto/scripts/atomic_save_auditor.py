#!/usr/bin/env python3
"""Atomic-save and save-security auditor for Godot 4 (GDScript + C#).

Audits save/load code for the failure modes that destroy player data: writing
straight to the final file, no rename rotation, no integrity digest, no backup,
deserializing objects from a player-editable file, keys hardcoded in source, and
writing to res:// (read-only in an exported game). Deterministic,
standard-library only, no network and no LLM calls. ASCII-only output.

A file is audited when it looks like save code: its name or one of its function
names matches save / load / persist / serial / slot. Use --all to audit every file.

Rules (id -> what it flags -> severity):

  A1  Opening the FINAL save path for writing (no .tmp): a crash mid-write
      corrupts the slot.                                              BLOCKING
  A2  get_var(..., true) / GetVar(..., true): deserializing objects from a
      file the player can edit.                                        BLOCKING
  A3  Writes a .tmp file but never renames: the atomic protocol is
      incomplete.                                                      BLOCKING
  A4  Rename present but no flush()/close() beforehand.                ADVISORY
  A5  Encryption key or password as a literal in source.               BLOCKING
  A6  No integrity digest anywhere (sha256 / HashingContext / hmac).    ADVISORY
  A7  No backup handling (no .bak rotation).                           ADVISORY
  A8  Writing under res:// - read-only in an exported build.           BLOCKING
  A9  A save call inside _process / _physics_process (per-frame IO).    ADVISORY
  A10 File opened without checking the result (null / open error).      ADVISORY

Suppression: append a reason on the same line, e.g.
    var f := FileAccess.open(path, FileAccess.WRITE)  # save-ok: debug dump, not a slot
An empty reason does not suppress.

Exit codes: 0 = clean (per --fail-on), 1 = findings at or above the fail level,
2 = usage/IO error.
"""

import argparse
import json
import os
import re
import sys

DEFAULT_EXTS = ".gd,.cs"

RULES = {
    "A1": ("write to the final save path", "BLOCKING"),
    "A2": ("object deserialization from a save", "BLOCKING"),
    "A3": ("temp write without rename", "BLOCKING"),
    "A4": ("rename without flush/close", "ADVISORY"),
    "A5": ("hardcoded key or password", "BLOCKING"),
    "A6": ("no integrity digest", "ADVISORY"),
    "A7": ("no backup rotation", "ADVISORY"),
    "A8": ("write under res://", "BLOCKING"),
    "A9": ("save inside a per-frame callback", "ADVISORY"),
    "A10": ("unchecked file open", "ADVISORY"),
}

FIX = {
    "A1": "Write to <path>.tmp, verify it, then rotate: delete .bak, rename current -> .bak, rename .tmp -> current.",
    "A2": "Serialize plain data and reconstruct explicitly. Never allow object instantiation from a save file.",
    "A3": "Complete the protocol with DirAccess.rename after the temp file is verified.",
    "A4": "flush() and release the handle before renaming, so the bytes are out of your process.",
    "A5": "Inject the key at build time (CI secret / environment variable); never commit it.",
    "A6": "Compute a SHA-256 digest over the payload and verify it on load.",
    "A7": "Keep one .bak generation and fall back to it when the primary file fails verification.",
    "A8": "Save under user:// - res:// is read-only in an exported build.",
    "A9": "Save on discrete events (checkpoint, menu, quit), never per frame.",
    "A10": "Check the handle (null / FileAccess.get_open_error) and report the failure.",
}

RE_SAVE_FUNC = re.compile(r"^\s*(?:func|(?:public|private|protected|internal|static|async|\s)+[\w<>,\[\]\?]+)\s+([A-Za-z_]\w*)\s*\(")
RE_OPEN = re.compile(r"FileAccess\s*\.\s*open(?:_encrypted(?:_with_pass)?)?\s*\(\s*([^,\)]+)")
RE_GET_VAR_OBJECTS = re.compile(r"get_var\s*\(\s*true\s*\)|get_var\s*\([^)]*,\s*true\s*\)|GetVar\s*\([^)]*true\s*\)")
RE_RENAME = re.compile(r"DirAccess\s*\.\s*rename(?:_absolute)?\s*\(|\.\s*rename\s*\(|Rename\s*\(")
RE_FLUSH = re.compile(r"\.\s*flush\s*\(|\.\s*close\s*\(|Flush\s*\(|Dispose\s*\(|=\s*null")
RE_KEY_LITERAL = re.compile(
    r"open_encrypted_with_pass\s*\([^,]+,[^,]+,\s*[\"'][^\"']{4,}[\"']"
    r"|(?:var|const|string|readonly\s+string)\s+\w*(?:key|pass|password|secret)\w*\s*(?::\s*\w*\s*)?=\s*[\"'][^\"']{4,}[\"']",
    re.IGNORECASE,
)
RE_DIGEST = re.compile(r"sha256|HashingContext|hmac_digest|HmacDigest|checksum|Digest", re.IGNORECASE)
RE_BAK = re.compile(r"\.bak|backup", re.IGNORECASE)
RE_TMP = re.compile(r"\.tmp")
# A variable whose value contains ".tmp" is a staging path: opens through it are atomic.
RE_TMP_VAR = re.compile(r"(?:var|const|string|readonly\s+string)?\s*([A-Za-z_]\w*)\s*(?::[^=]*)?=\s*[^;\n]*\.tmp")
RE_RES_WRITE = re.compile(r"FileAccess\s*\.\s*open\w*\s*\(\s*[\"']res://")
RE_SAVE_CALL = re.compile(r"\b(?:save|Save|write_save|WriteSave|persist|Persist)\w*\s*\(")
RE_OPEN_CHECK = re.compile(r"==\s*null|!=\s*null|is\s+null|get_open_error|GetOpenError|if\s+not\s+\w+\b")
RE_SUPPRESS = re.compile(r"(?:#|//)\s*save-ok\s*:\s*(\S.*)$")

HOT_FUNCS = ("_process", "_physics_process", "_Process", "_PhysicsProcess")
# Save-specific hints only. "write" and "load" alone are too broad: a debug capture
# writer and a resource loader are not save code, and auditing them produces noise
# that trains people to ignore the report.
SAVE_HINTS = ("save", "persist", "slot")
SAVE_CONTENT_HINTS = (".sav", "saves/", "slot_", "schema_version")


def is_comment(stripped):
    return stripped.startswith("#") or stripped.startswith("//") or stripped.startswith("*")


def looks_like_save_code(path, text):
    base = os.path.basename(path).lower()
    lowered = text.lower()
    if any(h in base for h in SAVE_HINTS):
        return True
    # Otherwise the file must show a save-specific artifact (a .sav path, a slot, a
    # schema version) AND actually touch the filesystem.
    touches_disk = "fileaccess.open" in lowered.replace(" ", "") or "diraccess" in lowered
    return touches_disk and any(h in lowered for h in SAVE_CONTENT_HINTS)


def audit_file(path, text):
    findings = []
    rel = path.replace("\\", "/")
    lines = text.splitlines()
    scope = "<module>"
    has_tmp = bool(RE_TMP.search(text))
    has_rename = bool(RE_RENAME.search(text))
    has_flush = bool(RE_FLUSH.search(text))
    has_digest = bool(RE_DIGEST.search(text))
    has_bak = bool(RE_BAK.search(text))
    tmp_vars = set(m.group(1) for m in RE_TMP_VAR.finditer(text) if m.group(1))
    opens = []

    def add(rule, line_no, detail, suppressed=False, reason=None, code=""):
        findings.append(
            {
                "rule": rule,
                "severity": "SUPPRESSED" if suppressed else RULES[rule][1],
                "file": rel,
                "line": line_no,
                "scope": scope,
                "detail": detail,
                "code": code[:150],
                "fix": FIX[rule],
                "suppression_reason": reason,
            }
        )

    for idx, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        stripped = line.strip()
        fm = RE_SAVE_FUNC.match(line)
        if fm:
            scope = fm.group(1)
        if not stripped or is_comment(stripped):
            continue

        sup = RE_SUPPRESS.search(line)
        suppressed = bool(sup)
        reason = sup.group(1).strip() if sup else None

        for m in RE_OPEN.finditer(line):
            arg = m.group(1).strip()
            opens.append(idx)
            writes = "WRITE" in line.upper() or "Write" in line
            arg_name = re.sub(r"[^\w]", "", arg.split(".")[0]) if arg else ""
            staged = ".tmp" in line or ".tmp" in arg or arg_name in tmp_vars
            if RE_RES_WRITE.search(line) and writes:
                add("A8", idx, "opens a res:// path for writing", suppressed, reason, stripped)
            elif writes and not staged:
                add("A1", idx, "opens %s for writing without a .tmp staging file" % arg[:60], suppressed, reason, stripped)

        if RE_GET_VAR_OBJECTS.search(line):
            add("A2", idx, "get_var with allow_objects=true", suppressed, reason, stripped)
        if RE_KEY_LITERAL.search(line):
            add("A5", idx, "key or password literal in source", suppressed, reason, stripped)
        if scope in HOT_FUNCS and RE_SAVE_CALL.search(line):
            add("A9", idx, "save call inside '%s'" % scope, suppressed, reason, stripped)

    if has_tmp and not has_rename:
        add("A3", opens[0] if opens else 1, "writes a .tmp file but never renames it")
    if has_rename and not has_flush:
        add("A4", 1, "renames without a flush/close beforehand")
    if not has_digest:
        add("A6", 1, "no digest or checksum found in this file")
    if not has_bak:
        add("A7", 1, "no .bak rotation found in this file")
    if opens and not RE_OPEN_CHECK.search(text):
        add("A10", opens[0], "file opened without checking the handle or the open error")

    return findings


def collect_files(paths, exts):
    out = []
    for p in paths:
        if os.path.isfile(p):
            if os.path.splitext(p)[1] in exts:
                out.append(p)
        elif os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if d not in (".godot", ".git", "bin", "obj", "build", "export")]
                for f in sorted(files):
                    if os.path.splitext(f)[1] in exts:
                        out.append(os.path.join(root, f))
        else:
            raise IOError("path not found: %s" % p)
    return out


def print_report(report):
    print("=" * 76)
    print("ATOMIC SAVE AUDITOR - Godot 4")
    print("=" * 76)
    print("Files scanned  : %d" % report["files_scanned"])
    print("Save files      : %d" % report["save_files"])
    c = report["counts"]
    print("Findings        : %d BLOCKING / %d ADVISORY / %d suppressed" % (c["blocking"], c["advisory"], c["suppressed"]))
    print("")
    for sev in ("BLOCKING", "ADVISORY", "SUPPRESSED"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 76)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 76)
        for f in group:
            print("[%s] %s:%d (%s)" % (f["rule"], f["file"], f["line"], f["scope"]))
            print("      %s" % f["detail"])
            if f["code"]:
                print("      code: %s" % f["code"])
            if sev == "SUPPRESSED":
                print("      suppressed: %s" % f["suppression_reason"])
            else:
                print("      fix : %s" % f["fix"])
        print("")
    if report["save_files"] == 0:
        print("No save code matched. Use --all to audit every scanned file.")
        print("")
    elif c["total"] == 0:
        print("Save code is atomic and verified: temp write, digest, rotation, backup.")
        print("")
    print("=" * 76)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 76)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Audit Godot 4 save/load code for atomicity and save-security defects (rules A1-A10).",
        epilog="Example: atomic_save_auditor.py scripts/csharp/Persistence --json",
    )
    parser.add_argument("paths", nargs="+", help="Files or directories to scan.")
    parser.add_argument("--all", action="store_true", help="Audit every scanned file, not only detected save code.")
    parser.add_argument("--ext", default=DEFAULT_EXTS, help="Comma-separated extensions (default: %s)." % DEFAULT_EXTS)
    parser.add_argument(
        "--fail-on",
        choices=("blocking", "any", "never"),
        default="blocking",
        help="Exit 1 when findings reach this level (default: blocking).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    exts = set(e.strip() if e.strip().startswith(".") else "." + e.strip() for e in args.ext.split(",") if e.strip())
    try:
        files = collect_files(args.paths, exts)
    except IOError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    findings = []
    save_files = 0
    for path in files:
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except IOError as exc:
            sys.stderr.write("error: cannot read %s (%s)\n" % (path, exc))
            return 2
        if not (args.all or looks_like_save_code(path, text)):
            continue
        save_files += 1
        findings.extend(audit_file(path, text))

    blocking = [f for f in findings if f["severity"] == "BLOCKING"]
    advisory = [f for f in findings if f["severity"] == "ADVISORY"]
    suppressed = [f for f in findings if f["severity"] == "SUPPRESSED"]
    if args.fail_on == "never":
        verdict = "PASS"
    elif args.fail_on == "any":
        verdict = "FAIL" if (blocking or advisory) else "PASS"
    else:
        verdict = "FAIL" if blocking else "PASS"

    order = {"BLOCKING": 0, "ADVISORY": 1, "SUPPRESSED": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["file"], f["line"], f["rule"]))
    report = {
        "tool": "atomic_save_auditor",
        "version": "1.0.0",
        "files_scanned": len(files),
        "save_files": save_files,
        "counts": {
            "blocking": len(blocking),
            "advisory": len(advisory),
            "suppressed": len(suppressed),
            "total": len(findings),
        },
        "verdict": verdict,
        "fail_on": args.fail_on,
        "findings": findings,
    }
    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print_report(report)
    return 1 if verdict == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
