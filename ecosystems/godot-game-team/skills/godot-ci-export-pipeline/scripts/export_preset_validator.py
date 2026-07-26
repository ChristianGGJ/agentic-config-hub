#!/usr/bin/env python3
"""Export-preset and CI-workflow validator for Godot 4 projects.

Validates `export_presets.cfg` (the file that decides what ships) and, optionally, a
CI workflow file (the thing that ships it). Catches missing presets, empty export
paths, encryption enabled without a key, secrets committed in plain text, and CI
steps that silently produce a broken artifact. Deterministic, standard-library only,
no network and no LLM calls. ASCII-only output.

Rules (id -> what it flags -> severity):

  Q1  A required preset is missing (--require-preset, repeatable).      BLOCKING
  Q2  A preset with an empty export_path.                               BLOCKING
  Q3  PCK encryption enabled with no script_encryption_key.             BLOCKING
  Q4  A non-empty script_encryption_key committed in the file.          BLOCKING
  Q5  A non-empty keystore/store password committed in the file.        BLOCKING
  Q6  export_path outside build/ or export/ (writes into the project).   ADVISORY
  Q7  A preset for a platform outside the declared scope (--platforms).  ADVISORY
  Q8  export_filter=all_resources with an empty exclude_filter: test
      fixtures and development assets ship with the game.               ADVISORY
  Q9  A preset with no [preset.N.options] section.                       ADVISORY
  Q10 Two presets sharing a name.                                        ADVISORY

With --workflow FILE (a CI workflow, checked line-wise):

  Q11 Checkout step without `lfs: true`: LFS assets arrive as pointer
      text and the artifact ships broken art.                           BLOCKING
  Q12 No test step (gut / dotnet test) before the export.                ADVISORY
  Q13 An export command without --headless.                              ADVISORY
  Q14 No artifact upload step: nothing to download and verify.           ADVISORY

Exit codes: 0 = clean (per --fail-on), 1 = findings at or above the fail level,
2 = usage/IO error.
"""

import argparse
import json
import os
import re
import sys

RULES = {
    "Q1": ("required preset missing", "BLOCKING"),
    "Q2": ("empty export_path", "BLOCKING"),
    "Q3": ("encryption without a key", "BLOCKING"),
    "Q4": ("encryption key committed", "BLOCKING"),
    "Q5": ("keystore password committed", "BLOCKING"),
    "Q6": ("export_path inside the project tree", "ADVISORY"),
    "Q7": ("preset outside the declared platform scope", "ADVISORY"),
    "Q8": ("everything exported, nothing excluded", "ADVISORY"),
    "Q9": ("preset without an options section", "ADVISORY"),
    "Q10": ("duplicate preset name", "ADVISORY"),
    "Q11": ("checkout without lfs: true", "BLOCKING"),
    "Q12": ("no test step before export", "ADVISORY"),
    "Q13": ("export without --headless", "ADVISORY"),
    "Q14": ("no artifact upload", "ADVISORY"),
}

FIX = {
    "Q1": "Create the preset in the editor (Project > Export) and commit export_presets.cfg.",
    "Q2": "Set export_path (e.g. build/windows/game.exe); an empty path exports nowhere.",
    "Q3": "Provide the key at build time, or disable PCK encryption.",
    "Q4": "Remove the key and inject it from a CI secret; rotate the old key.",
    "Q5": "Remove the password and inject it from a CI secret; rotate it.",
    "Q6": "Export into build/ (git-ignored), never into the project source tree.",
    "Q7": "Delete the preset, or widen the platform scope in context/ci-build-facts.md with a gate.",
    "Q8": "Exclude tests/, fixtures, and development-only assets from the shipped build.",
    "Q9": "Re-save the preset from the editor so its options block exists.",
    "Q10": "Rename one preset; the name is how the export command selects it.",
    "Q11": "Add `with: lfs: true` to the checkout step, or the artifact ships pointer files as art.",
    "Q12": "Run the test suite before exporting, and fail the job on a non-zero exit code.",
    "Q13": "Add --headless: a CI runner has no display.",
    "Q14": "Upload the artifact so a human can download and launch it.",
}

RE_SECTION = re.compile(r"^\s*\[([^\]]+)\]\s*$")
RE_KV = re.compile(r"^\s*([\w/\.]+)\s*=\s*(.*)$")
RE_PRESET = re.compile(r"^preset\.(\d+)$")
RE_PRESET_OPTIONS = re.compile(r"^preset\.(\d+)\.options$")


def unquote(value):
    value = value.strip()
    if value.startswith('"') and value.endswith('"') and len(value) >= 2:
        return value[1:-1]
    return value


def parse_presets(path):
    presets = {}
    options = {}
    current = None
    kind = None
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            sm = RE_SECTION.match(line)
            if sm:
                name = sm.group(1)
                pm = RE_PRESET.match(name)
                om = RE_PRESET_OPTIONS.match(name)
                if pm:
                    current = int(pm.group(1))
                    kind = "preset"
                    presets.setdefault(current, {})
                elif om:
                    current = int(om.group(1))
                    kind = "options"
                    options.setdefault(current, {})
                else:
                    current = None
                    kind = None
                continue
            kv = RE_KV.match(line)
            if kv and current is not None:
                key = kv.group(1)
                value = unquote(kv.group(2))
                if kind == "preset":
                    presets[current][key] = value
                else:
                    options[current][key] = value
    return presets, options


def truthy(value):
    return str(value).strip().lower() in ("true", "1", "yes")


def validate_presets(path, required, platforms):
    findings = []
    presets, options = parse_presets(path)
    rel = path.replace("\\", "/")

    def add(rule, where, detail):
        findings.append({"rule": rule, "severity": RULES[rule][1], "where": where, "detail": detail, "fix": FIX[rule]})

    names = {}
    summary_rows = []
    for index in sorted(presets):
        preset = presets[index]
        opts = options.get(index, {})
        name = preset.get("name", "<unnamed>")
        platform = preset.get("platform", "<unknown>")
        export_path = preset.get("export_path", "")
        where = "preset.%d '%s'" % (index, name)

        names.setdefault(name, []).append(index)
        summary_rows.append(
            {
                "index": index,
                "name": name,
                "platform": platform,
                "export_path": export_path,
                "runnable": truthy(preset.get("runnable", "false")),
                "has_options": index in options,
            }
        )

        if not export_path:
            add("Q2", where, "export_path is empty")
        elif not (export_path.startswith("build/") or export_path.startswith("export/") or export_path.startswith("../")):
            add("Q6", where, "export_path '%s' is not under build/ or export/" % export_path)

        if platforms and platform not in platforms:
            add("Q7", where, "platform '%s' is outside the declared scope (%s)" % (platform, ", ".join(sorted(platforms))))

        if index not in options:
            add("Q9", where, "no [preset.%d.options] section" % index)

        # encrypt_pck lives in the preset section; script_encryption_key in options.
        encrypt = truthy(
            preset.get("encrypt_pck", opts.get("binary_format/encrypt_pck", opts.get("encrypt_pck", "false")))
        )
        key = opts.get("script_encryption_key", preset.get("encryption_key", ""))
        if encrypt and not key:
            add("Q3", where, "PCK encryption enabled with no script_encryption_key")
        if key:
            add("Q4", where, "script_encryption_key is committed in the file")

        for opt_key, opt_value in sorted(opts.items()):
            if "password" in opt_key.lower() and opt_value.strip():
                add("Q5", where, "'%s' has a non-empty value" % opt_key)

        export_filter = preset.get("export_filter", "")
        exclude = preset.get("exclude_filter", "")
        if export_filter == "all_resources" and not exclude.strip():
            add("Q8", where, "all_resources with an empty exclude_filter (tests and fixtures will ship)")

    for name, indexes in sorted(names.items()):
        if len(indexes) > 1:
            add("Q10", "presets %s" % indexes, "duplicate preset name '%s'" % name)

    for want in required:
        if not any(row["name"] == want for row in summary_rows):
            add("Q1", want, "required preset not found in %s" % rel)

    return findings, summary_rows


def validate_workflow(path):
    findings = []
    rel = path.replace("\\", "/")
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        lines = fh.read().splitlines()
    text = "\n".join(lines)

    def add(rule, line_no, detail):
        findings.append(
            {"rule": rule, "severity": RULES[rule][1], "where": "%s:%d" % (rel, line_no), "detail": detail, "fix": FIX[rule]}
        )

    checkout_lines = [i for i, l in enumerate(lines, 1) if "actions/checkout" in l]
    for line_no in checkout_lines:
        window = "\n".join(lines[line_no - 1 : line_no + 6])
        if "lfs:" not in window or "lfs: false" in window:
            add("Q11", line_no, "checkout step without 'lfs: true'")

    if not re.search(r"gut_cmdln|dotnet\s+test|gdunit", text, re.IGNORECASE):
        add("Q12", 1, "no test step found in the workflow")

    export_lines = [i for i, l in enumerate(lines, 1) if "--export-release" in l or "--export-debug" in l]
    for line_no in export_lines:
        if "--headless" not in lines[line_no - 1]:
            add("Q13", line_no, "export command without --headless")

    if "upload-artifact" not in text:
        add("Q14", 1, "no artifact upload step found")

    return findings


def print_report(report):
    print("=" * 78)
    print("EXPORT PRESET / CI VALIDATOR - Godot 4")
    print("=" * 78)
    print("Presets file : %s" % report["presets_file"])
    print("Workflow     : %s" % (report["workflow_file"] or "(not provided)"))
    print("Presets      : %d" % len(report["presets"]))
    c = report["counts"]
    print("Findings     : %d BLOCKING / %d ADVISORY" % (c["blocking"], c["advisory"]))
    print("")
    if report["presets"]:
        print("%-4s %-22s %-18s %-24s %s" % ("#", "name", "platform", "export_path", "runnable"))
        print("-" * 78)
        for row in report["presets"]:
            print(
                "%-4d %-22s %-18s %-24s %s"
                % (row["index"], row["name"][:22], row["platform"][:18], (row["export_path"] or "-")[:24], row["runnable"])
            )
        print("")
    for sev in ("BLOCKING", "ADVISORY"):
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
        print("Export configuration is shippable: presets complete, no secrets, CI verifiable.")
        print("")
    print("=" * 78)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 78)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate export_presets.cfg and (optionally) a CI workflow (rules Q1-Q14).",
        epilog='Example: export_preset_validator.py export_presets.cfg --workflow .github/workflows/build.yml',
    )
    parser.add_argument("presets", help="Path to export_presets.cfg.")
    parser.add_argument("--workflow", help="Optional CI workflow file to check (line-wise).")
    parser.add_argument(
        "--require-preset",
        action="append",
        default=[],
        metavar="NAME",
        help="Preset name that must exist (repeatable; default: 'Windows Desktop').",
    )
    parser.add_argument(
        "--platforms",
        default="Windows Desktop",
        help="Comma-separated allowed platform values (default: 'Windows Desktop').",
    )
    parser.add_argument(
        "--fail-on",
        choices=("blocking", "any", "never"),
        default="blocking",
        help="Exit 1 when findings reach this level (default: blocking).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    if not os.path.isfile(args.presets):
        sys.stderr.write("error: presets file not found: %s\n" % args.presets)
        return 2
    if args.workflow and not os.path.isfile(args.workflow):
        sys.stderr.write("error: workflow file not found: %s\n" % args.workflow)
        return 2

    required = args.require_preset or ["Windows Desktop"]
    platforms = set(p.strip() for p in args.platforms.split(",") if p.strip())

    try:
        findings, presets = validate_presets(args.presets, required, platforms)
        if args.workflow:
            findings.extend(validate_workflow(args.workflow))
    except IOError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    blocking = [f for f in findings if f["severity"] == "BLOCKING"]
    advisory = [f for f in findings if f["severity"] == "ADVISORY"]
    if args.fail_on == "never":
        verdict = "PASS"
    elif args.fail_on == "any":
        verdict = "FAIL" if findings else "PASS"
    else:
        verdict = "FAIL" if blocking else "PASS"

    order = {"BLOCKING": 0, "ADVISORY": 1}
    findings.sort(key=lambda f: (order[f["severity"]], f["rule"], f["where"]))
    report = {
        "tool": "export_preset_validator",
        "version": "1.0.0",
        "presets_file": args.presets.replace("\\", "/"),
        "workflow_file": args.workflow.replace("\\", "/") if args.workflow else None,
        "presets": presets,
        "required": required,
        "platforms": sorted(platforms),
        "counts": {"blocking": len(blocking), "advisory": len(advisory), "total": len(findings)},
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
