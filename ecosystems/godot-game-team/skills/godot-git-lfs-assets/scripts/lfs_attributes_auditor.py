#!/usr/bin/env python3
"""Git LFS and repository-hygiene auditor for Godot 4 projects.

Checks that binary assets are LFS-tracked, that text assets are NOT (so scenes stay
diffable and mergeable), that generated directories are ignored, and that no
oversized or secret-looking file is committed. Emits a ready-to-paste
.gitattributes block for whatever is missing. Deterministic, standard-library only,
no network and no LLM calls. ASCII-only output.

Rules (id -> what it flags -> severity):

  L1  A binary extension present in the repository and not covered by an LFS
      pattern in .gitattributes.                                      BLOCKING
  L2  A TEXT extension covered by an LFS pattern: .tscn/.tres/.gd/.cs must
      stay diffable and mergeable.                                    BLOCKING
  L3  A required ignore missing from .gitignore (.godot/, bin/, obj/,
      .mono/, build/, export/).                                       BLOCKING
  L4  A file larger than --max-file-mb that is not LFS-covered.        BLOCKING
  L5  Total binary payload above --max-repo-mb.                         WARN
  L6  No .gitattributes at all.                                        BLOCKING
  L7  An LFS pattern for an extension with no files (dead pattern).      WARN
  L8  A secret-looking file committed (*.keystore, *.p12, *.pfx, *.pem)
      or export_presets.cfg carrying a non-empty password.            BLOCKING

Exit codes: 0 = clean (per --fail-on), 1 = findings at or above the fail level,
2 = usage/IO error.
"""

import argparse
import json
import os
import re
import sys

BINARY_EXTS = (
    ".png,.jpg,.jpeg,.webp,.bmp,.tga,.psd,.aseprite,.ase,.kra,.xcf,.svgz,"
    ".wav,.ogg,.mp3,.flac,.aiff,"
    ".ttf,.otf,.woff,.woff2,"
    ".mp4,.webm,.mov,"
    ".blend,.fbx,.glb,.gltf,.obj,.exr,.hdr,"
    ".zip,.7z,.rar,.pck,.exe,.dll,.so,.dylib,.res,.scn"
)
TEXT_EXTS = (
    ".tscn,.tres,.gd,.cs,.gdshader,.gdshaderinc,.cfg,.json,.md,.txt,.csv,.import,"
    ".uid,.yml,.yaml,.sln,.csproj,.editorconfig,.gitattributes,.gitignore,.svg,.xml"
)
REQUIRED_IGNORES = (".godot/", "bin/", "obj/", ".mono/", "build/", "export/")
SECRET_PATTERNS = (".keystore", ".jks", ".p12", ".pfx", ".pem", ".key")

RULES = {
    "L1": ("binary not LFS-tracked", "BLOCKING"),
    "L2": ("text file under LFS", "BLOCKING"),
    "L3": ("missing required ignore", "BLOCKING"),
    "L4": ("oversized file not in LFS", "BLOCKING"),
    "L5": ("repository payload above the ceiling", "WARN"),
    "L6": ("no .gitattributes", "BLOCKING"),
    "L7": ("dead LFS pattern", "WARN"),
    "L8": ("secret-looking file committed", "BLOCKING"),
}

FIX = {
    "L1": "Add the LFS pattern (see the suggested block below) BEFORE adding more files of this type.",
    "L2": "Remove the pattern: text assets must stay diffable, or scene review and merging become impossible.",
    "L3": "Add the ignore. Generated directories in history are pure repository bloat.",
    "L4": "Track it in LFS, or keep it outside the repository entirely.",
    "L5": "Audit the largest assets; consider external storage for source art (.psd, .kra).",
    "L6": "Create .gitattributes with the suggested block.",
    "L7": "Remove the unused pattern, or add the assets it was meant for.",
    "L8": "Remove the file from the repository and rotate the credential. Inject secrets at build time.",
}

RE_LFS_LINE = re.compile(r"^\s*([^\s#]+)\s+.*filter=lfs")
RE_PASSWORD = re.compile(r"password\s*=\s*\"([^\"]+)\"", re.IGNORECASE)


def parse_exts(text):
    return set(e.strip().lower() for e in text.split(",") if e.strip())


def parse_gitattributes(path):
    patterns = []
    if not os.path.isfile(path):
        return None
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            m = RE_LFS_LINE.match(line)
            if m:
                patterns.append(m.group(1))
    return patterns


def parse_gitignore(path):
    entries = []
    if not os.path.isfile(path):
        return entries
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                entries.append(stripped)
    return entries


def pattern_covers(pattern, ext):
    """True when an LFS pattern covers files with this extension."""
    pattern = pattern.strip().lower()
    if pattern in ("*", "**"):
        return True
    if pattern.startswith("*") and pattern.endswith(ext):
        return True
    return pattern.endswith(ext)


def audit(root, binary_exts, text_exts, max_file_mb, max_repo_mb):
    findings = []
    attributes = parse_gitattributes(os.path.join(root, ".gitattributes"))
    ignores = parse_gitignore(os.path.join(root, ".gitignore"))

    if attributes is None:
        findings.append({"rule": "L6", "severity": "BLOCKING", "where": ".gitattributes", "detail": "file not found", "fix": FIX["L6"]})
        attributes = []

    for required in REQUIRED_IGNORES:
        base = required.rstrip("/")
        if not any(entry.rstrip("/") == base for entry in ignores):
            findings.append(
                {"rule": "L3", "severity": "BLOCKING", "where": ".gitignore", "detail": "missing '%s'" % required, "fix": FIX["L3"]}
            )

    by_ext = {}
    big_files = []
    secrets = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", ".godot", ".mono", "bin", "obj", "build", "export", "__pycache__")]
        for name in filenames:
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root).replace("\\", "/")
            ext = os.path.splitext(name)[1].lower()
            try:
                size = os.path.getsize(path)
            except OSError:
                continue
            entry = by_ext.setdefault(ext or "<none>", {"count": 0, "bytes": 0, "example": rel})
            entry["count"] += 1
            entry["bytes"] += size

            if any(name.lower().endswith(s) for s in SECRET_PATTERNS):
                secrets.append(rel)
            if name == "export_presets.cfg":
                try:
                    with open(path, "r", encoding="utf-8", errors="replace") as fh:
                        for line in fh:
                            pm = RE_PASSWORD.search(line)
                            if pm and pm.group(1).strip():
                                secrets.append("%s (non-empty password)" % rel)
                                break
                except IOError:
                    pass

            covered = any(pattern_covers(p, ext) for p in attributes) if ext else False
            if size > max_file_mb * 1024 * 1024 and not covered:
                big_files.append((rel, size))

    for ext, data in sorted(by_ext.items()):
        covered = any(pattern_covers(p, ext) for p in attributes)
        if ext in binary_exts and not covered:
            findings.append(
                {
                    "rule": "L1",
                    "severity": "BLOCKING",
                    "where": ext,
                    "detail": "%d file(s), %.1f MB, no LFS pattern (e.g. %s)" % (data["count"], data["bytes"] / 1048576.0, data["example"]),
                    "fix": FIX["L1"],
                }
            )
        if ext in text_exts and covered:
            findings.append(
                {
                    "rule": "L2",
                    "severity": "BLOCKING",
                    "where": ext,
                    "detail": "%d text file(s) matched by an LFS pattern" % data["count"],
                    "fix": FIX["L2"],
                }
            )

    for pattern in attributes:
        ext = os.path.splitext(pattern)[1].lower()
        if ext and ext not in by_ext:
            findings.append(
                {"rule": "L7", "severity": "WARN", "where": pattern, "detail": "pattern matches no file in the repository", "fix": FIX["L7"]}
            )

    for rel, size in big_files:
        findings.append(
            {
                "rule": "L4",
                "severity": "BLOCKING",
                "where": rel,
                "detail": "%.1f MB exceeds --max-file-mb %d and is not LFS-covered" % (size / 1048576.0, max_file_mb),
                "fix": FIX["L4"],
            }
        )

    for rel in sorted(set(secrets)):
        findings.append({"rule": "L8", "severity": "BLOCKING", "where": rel, "detail": "credential-like file in the repository", "fix": FIX["L8"]})

    binary_bytes = sum(d["bytes"] for e, d in by_ext.items() if e in binary_exts)
    if binary_bytes > max_repo_mb * 1024 * 1024:
        findings.append(
            {
                "rule": "L5",
                "severity": "WARN",
                "where": "<repo>",
                "detail": "binary payload %.1f MB exceeds --max-repo-mb %d" % (binary_bytes / 1048576.0, max_repo_mb),
                "fix": FIX["L5"],
            }
        )

    missing = sorted(
        ext
        for ext, data in by_ext.items()
        if ext in binary_exts and not any(pattern_covers(p, ext) for p in attributes)
    )
    suggested = ["*%s filter=lfs diff=lfs merge=lfs -text" % ext for ext in missing]

    summary = {
        "root": root.replace("\\", "/"),
        "lfs_patterns": attributes,
        "extensions": dict((e, {"count": d["count"], "mb": round(d["bytes"] / 1048576.0, 2)}) for e, d in sorted(by_ext.items())),
        "binary_mb": round(binary_bytes / 1048576.0, 2),
        "suggested_gitattributes": suggested,
        "ignores_present": ignores,
    }
    return findings, summary


def print_report(report):
    s = report["summary"]
    print("=" * 78)
    print("GIT LFS / REPO HYGIENE AUDITOR - Godot 4")
    print("=" * 78)
    print("Root          : %s" % s["root"])
    print("LFS patterns  : %d" % len(s["lfs_patterns"]))
    print("Binary payload: %.1f MB" % s["binary_mb"])
    c = report["counts"]
    print("Findings      : %d BLOCKING / %d WARN" % (c["blocking"], c["warn"]))
    print("")
    interesting = [(e, d) for e, d in s["extensions"].items() if d["count"] and e != "<none>"]
    interesting.sort(key=lambda kv: -kv[1]["mb"])
    if interesting:
        print("%-14s %8s %10s  %s" % ("extension", "files", "MB", "lfs"))
        print("-" * 78)
        for ext, data in interesting[:20]:
            covered = "yes" if any(pattern_covers(p, ext) for p in s["lfs_patterns"]) else "no"
            print("%-14s %8d %10.2f  %s" % (ext, data["count"], data["mb"], covered))
        print("")
    for sev in ("BLOCKING", "WARN"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 78)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 78)
        for f in group:
            print("[%s] %s" % (f["rule"], f["where"]))
            print("      %s" % f["detail"])
            print("      fix : %s" % f["fix"])
        print("")
    if s["suggested_gitattributes"]:
        print("Suggested .gitattributes additions")
        print("-" * 78)
        for line in s["suggested_gitattributes"]:
            print("  %s" % line)
        print("")
        print("  NOTE: .gitattributes only affects files added AFTER it exists. Retro-tracking")
        print("  existing binaries needs `git lfs migrate import`, which REWRITES HISTORY and")
        print("  requires a human gate plus a re-clone by everyone.")
        print("")
    if c["total"] == 0:
        print("Repository hygiene is clean: binaries in LFS, text diffable, generated dirs ignored.")
        print("")
    print("=" * 78)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 78)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Audit Git LFS coverage and repository hygiene for a Godot project (rules L1-L8).",
        epilog="Example: lfs_attributes_auditor.py . --max-file-mb 50 --json",
    )
    parser.add_argument("root", help="Repository root.")
    parser.add_argument("--binary-ext", default=BINARY_EXTS, help="Comma-separated binary extensions.")
    parser.add_argument("--text-ext", default=TEXT_EXTS, help="Comma-separated text extensions that must NOT be in LFS.")
    parser.add_argument("--max-file-mb", type=int, default=50, help="Per-file ceiling without LFS (default: 50).")
    parser.add_argument("--max-repo-mb", type=int, default=1024, help="Binary payload warning ceiling (default: 1024).")
    parser.add_argument(
        "--fail-on",
        choices=("blocking", "any", "never"),
        default="blocking",
        help="Exit 1 when findings reach this level (default: blocking).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    if not os.path.isdir(args.root):
        sys.stderr.write("error: directory not found: %s\n" % args.root)
        return 2

    findings, summary = audit(
        args.root, parse_exts(args.binary_ext), parse_exts(args.text_ext), args.max_file_mb, args.max_repo_mb
    )
    blocking = [f for f in findings if f["severity"] == "BLOCKING"]
    warns = [f for f in findings if f["severity"] == "WARN"]
    if args.fail_on == "never":
        verdict = "PASS"
    elif args.fail_on == "any":
        verdict = "FAIL" if findings else "PASS"
    else:
        verdict = "FAIL" if blocking else "PASS"

    order = {"BLOCKING": 0, "WARN": 1}
    findings.sort(key=lambda f: (order[f["severity"]], f["rule"], f["where"]))
    report = {
        "tool": "lfs_attributes_auditor",
        "version": "1.0.0",
        "summary": summary,
        "counts": {"blocking": len(blocking), "warn": len(warns), "total": len(findings)},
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
