#!/usr/bin/env python3
"""Texture import-settings auditor for Godot 4 projects.

Audits the `.import` files Godot writes next to each texture against the project's
import policy, and reads PNG dimensions straight from the file header to catch
oversized atlases. Wrong import settings are invisible in the editor and show up
as blurry pixel art, wasted VRAM, or a silent re-import to a lossy format.
Deterministic, standard-library only, no network and no LLM calls. ASCII-only
output.

Profiles
--------
  pixel-art (default): nearest filtering, no mipmaps, lossless compression,
                       3D detection off, no alpha-border bleed
  smooth:              linear filtering, mipmaps when minified, VRAM compression
                       for large textures

Rules (id -> what it flags -> severity):

  M1  mipmaps/generate=true under the pixel-art profile (blur + memory).  WARN
  M2  compress/mode outside the profile's allowed set.                    WARN
  M3  detect_3d/compress_to != 0: the texture can be silently re-imported
      to a VRAM-compressed format the moment it is used in 3D.            WARN
  M4  process/fix_alpha_border=true under the pixel-art profile.          WARN
  M5  An image file with no sibling .import (not imported yet).           INFO
  M6  PNG dimension above --max-dimension (default 4096).                 ERROR
  M7  .import file with no [params] section, or unparseable.              ERROR
  M8  smooth profile: lossless compression on a texture larger than
      --large-threshold (VRAM waste).                                     WARN

Exit codes: 0 = PASS, 1 = findings at the fail level, 2 = usage/IO error.
"""

import argparse
import json
import os
import re
import struct
import sys

IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".svg")

# Godot 4 texture compress modes (VERIFY against the installed build before
# treating the numbers as authoritative - context/render-pipeline-facts.md).
COMPRESS_MODES = {0: "Lossless", 1: "Lossy", 2: "VRAM Compressed", 3: "VRAM Uncompressed", 4: "Basis Universal"}
PROFILES = {
    "pixel-art": {"allowed_compress": (0,), "mipmaps": False, "fix_alpha_border": False},
    "smooth": {"allowed_compress": (0, 2, 3), "mipmaps": None, "fix_alpha_border": None},
}

RE_SECTION = re.compile(r"^\s*\[([^\]]+)\]\s*$")
RE_KV = re.compile(r"^\s*([\w/\.]+)\s*=\s*(.+?)\s*$")

FIX = {
    "M1": "Disable mipmaps for 2D pixel art; they blur minified sprites and cost memory.",
    "M2": "Use a compression mode allowed by the profile (pixel art: Lossless).",
    "M3": "Set detect_3d/compress_to=0 so the texture is never silently re-imported.",
    "M4": "Disable fix_alpha_border for hard-edged pixel art (VERIFY visually).",
    "M5": "Open the project once so Godot imports the asset, then commit the .import file.",
    "M6": "Split the atlas: keep pages within the max texture size of the lowest target.",
    "M7": "Delete the .import file and let Godot regenerate it.",
    "M8": "Use VRAM Compressed for large smooth textures; Lossless wastes VRAM.",
}


def parse_import(path):
    """Return (sections dict, error string or None)."""
    sections = {}
    current = None
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                sm = RE_SECTION.match(line)
                if sm:
                    current = sm.group(1)
                    sections.setdefault(current, {})
                    continue
                kv = RE_KV.match(line)
                if kv and current is not None:
                    raw = kv.group(2).strip()
                    if raw.lower() == "true":
                        value = True
                    elif raw.lower() == "false":
                        value = False
                    elif re.match(r"^-?\d+$", raw):
                        value = int(raw)
                    elif re.match(r"^-?\d+\.\d+$", raw):
                        value = float(raw)
                    else:
                        value = raw.strip('"')
                    sections[current][kv.group(1)] = value
    except IOError as exc:
        return {}, str(exc)
    return sections, None


def png_dimensions(path):
    """Read width/height from a PNG header. Returns (w, h) or None."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(24)
    except IOError:
        return None
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return (width, height)


def audit(root, profile_name, max_dimension, large_threshold):
    findings = []
    textures = []
    profile = PROFILES[profile_name]

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".godot", ".git", "bin", "obj", "build", "export")]
        for name in sorted(filenames):
            lower = name.lower()
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root).replace("\\", "/")

            if lower.endswith(".import"):
                continue
            if not lower.endswith(IMAGE_EXTS):
                continue

            import_path = path + ".import"
            entry = {"file": rel, "dimensions": None, "compress_mode": None, "mipmaps": None, "imported": False}

            dims = png_dimensions(path) if lower.endswith(".png") else None
            entry["dimensions"] = list(dims) if dims else None
            if dims and max(dims) > max_dimension:
                findings.append(
                    {
                        "rule": "M6",
                        "severity": "ERROR",
                        "where": rel,
                        "detail": "%dx%d exceeds --max-dimension %d" % (dims[0], dims[1], max_dimension),
                        "fix": FIX["M6"],
                    }
                )

            if not os.path.isfile(import_path):
                findings.append(
                    {"rule": "M5", "severity": "INFO", "where": rel, "detail": "no .import sibling", "fix": FIX["M5"]}
                )
                textures.append(entry)
                continue

            entry["imported"] = True
            sections, error = parse_import(import_path)
            if error or "params" not in sections:
                findings.append(
                    {
                        "rule": "M7",
                        "severity": "ERROR",
                        "where": rel + ".import",
                        "detail": error or "no [params] section",
                        "fix": FIX["M7"],
                    }
                )
                textures.append(entry)
                continue

            params = sections["params"]
            compress_mode = params.get("compress/mode")
            mipmaps = params.get("mipmaps/generate")
            detect_3d = params.get("detect_3d/compress_to")
            fix_border = params.get("process/fix_alpha_border")
            entry["compress_mode"] = compress_mode
            entry["mipmaps"] = mipmaps

            if profile["mipmaps"] is False and mipmaps is True:
                findings.append(
                    {"rule": "M1", "severity": "WARN", "where": rel, "detail": "mipmaps enabled", "fix": FIX["M1"]}
                )
            if compress_mode is not None and compress_mode not in profile["allowed_compress"]:
                findings.append(
                    {
                        "rule": "M2",
                        "severity": "WARN",
                        "where": rel,
                        "detail": "compress/mode=%s (%s) not allowed by profile '%s'"
                        % (compress_mode, COMPRESS_MODES.get(compress_mode, "unknown"), profile_name),
                        "fix": FIX["M2"],
                    }
                )
            if detect_3d not in (None, 0):
                findings.append(
                    {
                        "rule": "M3",
                        "severity": "WARN",
                        "where": rel,
                        "detail": "detect_3d/compress_to=%s" % detect_3d,
                        "fix": FIX["M3"],
                    }
                )
            if profile["fix_alpha_border"] is False and fix_border is True:
                findings.append(
                    {"rule": "M4", "severity": "WARN", "where": rel, "detail": "fix_alpha_border enabled", "fix": FIX["M4"]}
                )
            if (
                profile_name == "smooth"
                and compress_mode == 0
                and dims
                and max(dims) > large_threshold
            ):
                findings.append(
                    {
                        "rule": "M8",
                        "severity": "WARN",
                        "where": rel,
                        "detail": "lossless compression on a %dx%d texture" % dims,
                        "fix": FIX["M8"],
                    }
                )

            textures.append(entry)

    return findings, textures


def print_report(report):
    print("=" * 78)
    print("TEXTURE IMPORT SETTINGS AUDITOR - Godot 4")
    print("=" * 78)
    print("Root      : %s" % report["root"])
    print("Profile   : %s" % report["profile"])
    print("Textures  : %d (%d imported)" % (report["texture_count"], report["imported_count"]))
    c = report["counts"]
    print("Findings  : %d ERROR / %d WARN / %d INFO" % (c["error"], c["warn"], c["info"]))
    print("")
    if report["textures"]:
        print("%-44s %-12s %-18s %s" % ("texture", "dimensions", "compress", "mipmaps"))
        print("-" * 78)
        for t in report["textures"][:40]:
            dims = "%dx%d" % tuple(t["dimensions"]) if t["dimensions"] else "-"
            mode = COMPRESS_MODES.get(t["compress_mode"], "-") if t["compress_mode"] is not None else "-"
            print("%-44s %-12s %-18s %s" % (t["file"][-44:], dims, mode, t["mipmaps"] if t["mipmaps"] is not None else "-"))
        if len(report["textures"]) > 40:
            print("  ... %d more" % (len(report["textures"]) - 40))
        print("")
    for sev in ("ERROR", "WARN", "INFO"):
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
    if c["total"] == 0:
        print("Import settings match the '%s' profile." % report["profile"])
        print("")
    print("=" * 78)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 78)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Audit Godot 4 texture .import settings against an import profile (rules M1-M8).",
        epilog="Example: import_settings_auditor.py assets/ --profile pixel-art --max-dimension 4096",
    )
    parser.add_argument("root", help="Directory to walk (usually assets/).")
    parser.add_argument("--profile", choices=sorted(PROFILES), default="pixel-art", help="Import policy (default: pixel-art).")
    parser.add_argument("--max-dimension", type=int, default=4096, help="Maximum texture side in pixels (default: 4096).")
    parser.add_argument("--large-threshold", type=int, default=1024, help="Above this side, 'smooth' expects VRAM compression (default: 1024).")
    parser.add_argument(
        "--fail-on",
        choices=("error", "any", "never"),
        default="error",
        help="Exit 1 when findings reach this level (default: error).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    if not os.path.isdir(args.root):
        sys.stderr.write("error: directory not found: %s\n" % args.root)
        return 2

    findings, textures = audit(args.root, args.profile, args.max_dimension, args.large_threshold)
    errors = [f for f in findings if f["severity"] == "ERROR"]
    warns = [f for f in findings if f["severity"] == "WARN"]
    infos = [f for f in findings if f["severity"] == "INFO"]
    if args.fail_on == "never":
        verdict = "PASS"
    elif args.fail_on == "any":
        verdict = "FAIL" if (errors or warns) else "PASS"
    else:
        verdict = "FAIL" if errors else "PASS"

    order = {"ERROR": 0, "WARN": 1, "INFO": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["rule"], f["where"]))
    report = {
        "tool": "import_settings_auditor",
        "version": "1.0.0",
        "root": args.root.replace("\\", "/"),
        "profile": args.profile,
        "texture_count": len(textures),
        "imported_count": len([t for t in textures if t["imported"]]),
        "textures": textures,
        "counts": {"error": len(errors), "warn": len(warns), "info": len(infos), "total": len(findings)},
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
