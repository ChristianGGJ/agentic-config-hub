#!/usr/bin/env python3
"""Save schema and migration-chain validator.

A save format change is the least reversible thing a game team ships: get it wrong
and a player's progress is gone. This validates the declared schema history and the
migration chain BEFORE the code exists - contiguous versions, no gaps in the chain,
a fixture per supported version, no unserializable field types, and no type change
without a migration step. Deterministic, standard-library only, no network and no
LLM calls. ASCII-only output.

Input: a schema spec JSON.

  {
    "current_version": 3,
    "oldest_supported": 1,
    "unknown_field_policy": "preserve",
    "schemas": [
      {"version": 1, "fields": {"room": "string", "player": "dict"}},
      {"version": 2, "fields": {"room": "string", "player": "dict", "volume": "float"}},
      {"version": 3, "fields": {"room_id": "string", "player": "dict", "volume": "float"}}
    ],
    "migrations": [
      {"from": 1, "to": 2, "impl": "scripts/csharp/Persistence/Migrations/V1ToV2.cs",
       "changes": [{"op": "add", "field": "volume", "default": 0.8}]},
      {"from": 2, "to": 3, "impl": "scripts/csharp/Persistence/Migrations/V2ToV3.cs",
       "changes": [{"op": "rename", "field": "room", "to": "room_id"}]}
    ],
    "fixtures": [
      {"version": 1, "path": "tests/fixtures/saves/v1.sav"},
      {"version": 2, "path": "tests/fixtures/saves/v2.sav"}
    ]
  }

Field types: primitives (int, float, bool, string, string_name), containers
(dict, array), engine value types (vector2, color), and "resource_data".
Anything else - node, nodepath, object, callable - is unserializable.

Rules (id -> what it flags -> severity):

  G1  Malformed spec (missing current_version / schemas / migrations).    ERROR
  G2  Duplicate or non-contiguous schema versions.                        ERROR
  G3  current_version has no schema entry.                                ERROR
  G4  Gap in the migration chain over oldest_supported..current.          ERROR
  G5  Migration that is not between adjacent versions.                    ERROR
  G6  Migration impl file missing (checked with --project-root).           WARN
  G7  Supported version below current with no fixture.                     ERROR
  G8  Fixture file missing on disk (checked with --project-root).          WARN
  G9  Field type changed between adjacent versions with no convert/rename
      change entry.                                                        ERROR
  G10 Field removed between versions while unknown_field_policy is
      'reject' (an older save then fails to load).                         WARN
  G11 unknown_field_policy not 'preserve' or 'reject'.                     ERROR
  G12 Unserializable field type (node / nodepath / object / callable).     ERROR

Exit codes: 0 = PASS, 1 = findings at the fail level, 2 = usage/IO/parse error.
"""

import argparse
import json
import os
import sys

SERIALIZABLE = {
    "int",
    "float",
    "bool",
    "string",
    "string_name",
    "dict",
    "array",
    "vector2",
    "vector2i",
    "color",
    "resource_data",
}
FORBIDDEN = {"node", "nodepath", "object", "callable", "signal", "rid"}

FIX = {
    "G1": "Fill the missing field; the shape is in the tool docstring and context/save-format-spec.md.",
    "G2": "Schema versions are contiguous integers, one entry each.",
    "G3": "Add a schema entry for current_version.",
    "G4": "Ship a migration for every step from oldest_supported to current. No gaps, ever.",
    "G5": "Migrations move exactly one version forward (N -> N+1).",
    "G6": "Create the migration implementation, or fix the path.",
    "G7": "Add a fixture save for this version plus a test that loads it (save-format-spec M8).",
    "G8": "Commit the fixture file, or fix the path.",
    "G9": "A type change needs an explicit convert (or rename) change entry in the migration.",
    "G10": "Either preserve unknown fields, or ship a migration that drops the field deliberately.",
    "G11": "Use 'preserve' (older/newer saves degrade) or 'reject' (explicit refusal).",
    "G12": "Serialize data, never engine objects: store ids and values (save-format-spec).",
}


def finding(rule, severity, where, detail):
    return {"rule": rule, "severity": severity, "where": where, "detail": detail, "fix": FIX[rule]}


def validate(spec, project_root):
    findings = []
    current = spec.get("current_version")
    schemas = spec.get("schemas")
    migrations = spec.get("migrations")
    oldest = spec.get("oldest_supported", 1)
    policy = spec.get("unknown_field_policy", "preserve")

    if not isinstance(current, int):
        findings.append(finding("G1", "ERROR", "<spec>", "missing integer 'current_version'"))
    if not isinstance(schemas, list) or not schemas:
        findings.append(finding("G1", "ERROR", "<spec>", "missing or empty 'schemas'"))
        return findings, {}
    if not isinstance(migrations, list):
        findings.append(finding("G1", "ERROR", "<spec>", "'migrations' must be an array"))
        migrations = []
    if policy not in ("preserve", "reject"):
        findings.append(finding("G11", "ERROR", "<spec>", "unknown_field_policy '%s'" % policy))

    by_version = {}
    for i, schema in enumerate(schemas):
        if not isinstance(schema, dict) or not isinstance(schema.get("version"), int):
            findings.append(finding("G1", "ERROR", "schemas[%d]" % i, "schema without an integer 'version'"))
            continue
        v = schema["version"]
        if v in by_version:
            findings.append(finding("G2", "ERROR", "v%d" % v, "duplicate schema version"))
            continue
        by_version[v] = schema.get("fields") or {}

    versions = sorted(by_version)
    if versions:
        expected = list(range(versions[0], versions[-1] + 1))
        if versions != expected:
            missing = sorted(set(expected) - set(versions))
            findings.append(finding("G2", "ERROR", "<spec>", "schema versions are not contiguous; missing %s" % missing))
    if isinstance(current, int) and current not in by_version:
        findings.append(finding("G3", "ERROR", "v%s" % current, "current_version has no schema entry"))

    # G12: unserializable types
    for v in versions:
        fields = by_version[v]
        if not isinstance(fields, dict):
            findings.append(finding("G1", "ERROR", "v%d" % v, "'fields' must be an object"))
            continue
        for name, ftype in sorted(fields.items()):
            type_name = str(ftype).lower()
            if type_name in FORBIDDEN:
                findings.append(finding("G12", "ERROR", "v%d.%s" % (v, name), "unserializable type '%s'" % ftype))
            elif type_name not in SERIALIZABLE:
                findings.append(finding("G12", "ERROR", "v%d.%s" % (v, name), "unknown field type '%s'" % ftype))

    # Migration chain
    steps = {}
    for i, mig in enumerate(migrations):
        if not isinstance(mig, dict) or not isinstance(mig.get("from"), int) or not isinstance(mig.get("to"), int):
            findings.append(finding("G1", "ERROR", "migrations[%d]" % i, "migration without integer from/to"))
            continue
        src, dst = mig["from"], mig["to"]
        if dst != src + 1:
            findings.append(finding("G5", "ERROR", "v%d -> v%d" % (src, dst), "migration is not a single step"))
            continue
        steps[src] = mig
        impl = mig.get("impl")
        if project_root and impl and not os.path.isfile(os.path.join(project_root, impl)):
            findings.append(finding("G6", "WARN", "v%d -> v%d" % (src, dst), "impl not found: %s" % impl))

    if isinstance(current, int):
        for v in range(oldest, current):
            if v not in steps:
                findings.append(finding("G4", "ERROR", "v%d -> v%d" % (v, v + 1), "missing migration step"))

    # G9 / G10: field diffs vs declared change ops
    for v in versions:
        nxt = v + 1
        if nxt not in by_version:
            continue
        before = by_version[v] or {}
        after = by_version[nxt] or {}
        mig = steps.get(v) or {}
        changes = mig.get("changes") or []
        ops = []
        for ch in changes:
            if isinstance(ch, dict):
                ops.append((str(ch.get("op", "")).lower(), ch.get("field"), ch.get("to")))

        for name in sorted(set(before) & set(after)):
            if str(before[name]).lower() != str(after[name]).lower():
                covered = any(
                    op in ("convert", "change", "cast") and field == name for op, field, _to in ops
                )
                if not covered:
                    findings.append(
                        finding(
                            "G9",
                            "ERROR",
                            "v%d -> v%d %s" % (v, nxt, name),
                            "type changed %s -> %s with no convert step" % (before[name], after[name]),
                        )
                    )
        removed = sorted(set(before) - set(after))
        for name in removed:
            renamed = any(op == "rename" and field == name for op, field, _to in ops)
            dropped = any(op in ("remove", "drop") and field == name for op, field, _to in ops)
            if renamed or dropped:
                continue
            if policy == "reject":
                findings.append(
                    finding("G10", "WARN", "v%d -> v%d %s" % (v, nxt, name), "field removed with policy 'reject'")
                )

    # Fixtures
    fixtures = spec.get("fixtures") or []
    fixture_versions = set()
    for fx in fixtures:
        if isinstance(fx, dict) and isinstance(fx.get("version"), int):
            fixture_versions.add(fx["version"])
            path = fx.get("path")
            if project_root and path and not os.path.isfile(os.path.join(project_root, path)):
                findings.append(finding("G8", "WARN", "v%d fixture" % fx["version"], "file not found: %s" % path))
    if isinstance(current, int):
        for v in range(oldest, current):
            if v not in fixture_versions:
                findings.append(finding("G7", "ERROR", "v%d" % v, "supported version has no fixture save"))

    summary = {
        "current_version": current,
        "oldest_supported": oldest,
        "unknown_field_policy": policy,
        "schema_versions": versions,
        "field_counts": dict(("v%d" % v, len(by_version[v] or {})) for v in versions),
        "migration_steps": ["v%d -> v%d" % (m["from"], m["to"]) for m in migrations if isinstance(m.get("from"), int)],
        "fixtures": sorted(fixture_versions),
        "chain_complete": isinstance(current, int) and all(v in steps for v in range(oldest, current)),
    }
    return findings, summary


def print_report(report):
    s = report["summary"]
    print("=" * 76)
    print("SAVE SCHEMA / MIGRATION VALIDATOR")
    print("=" * 76)
    print("Spec        : %s" % report["input"])
    if s:
        print("Versions    : %s (current %s, oldest supported %s)" % (s.get("schema_versions"), s.get("current_version"), s.get("oldest_supported")))
        print("Policy      : unknown fields -> %s" % s.get("unknown_field_policy"))
        print("Chain       : %s%s" % (", ".join(s.get("migration_steps", [])) or "none", "" if s.get("chain_complete") else "   [INCOMPLETE]"))
        print("Fixtures    : %s" % (s.get("fixtures") or "none"))
        print("Fields      : %s" % ", ".join("%s=%d" % kv for kv in sorted(s.get("field_counts", {}).items())))
    c = report["counts"]
    print("Findings    : %d ERROR / %d WARN" % (c["error"], c["warn"]))
    print("")
    for sev in ("ERROR", "WARN"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 76)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 76)
        for f in group:
            print("[%s] %s" % (f["rule"], f["where"]))
            print("      %s" % f["detail"])
            print("      fix : %s" % f["fix"])
        print("")
    if c["total"] == 0:
        print("Schema history is sound: contiguous, migrated end to end, fixtures present.")
        print("")
    print("=" * 76)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 76)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Validate a save schema history and its migration chain (rules G1-G12).",
        epilog="Example: save_schema_migration_validator.py save_schema.json --project-root . --json",
    )
    parser.add_argument("spec", help="Schema spec JSON file.")
    parser.add_argument("--project-root", help="Resolve impl and fixture paths against this root.")
    parser.add_argument(
        "--fail-on",
        choices=("error", "any", "never"),
        default="error",
        help="Exit 1 when findings reach this level (default: error).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    if not os.path.isfile(args.spec):
        sys.stderr.write("error: spec not found: %s\n" % args.spec)
        return 2
    try:
        with open(args.spec, "r", encoding="utf-8") as fh:
            spec = json.load(fh)
    except (IOError, ValueError) as exc:
        sys.stderr.write("error: cannot parse %s (%s)\n" % (args.spec, exc))
        return 2
    if not isinstance(spec, dict):
        sys.stderr.write("error: spec root must be a JSON object\n")
        return 2

    findings, summary = validate(spec, args.project_root)
    errors = [f for f in findings if f["severity"] == "ERROR"]
    warns = [f for f in findings if f["severity"] == "WARN"]
    if args.fail_on == "never":
        verdict = "PASS"
    elif args.fail_on == "any":
        verdict = "FAIL" if findings else "PASS"
    else:
        verdict = "FAIL" if errors else "PASS"

    order = {"ERROR": 0, "WARN": 1}
    findings.sort(key=lambda f: (order[f["severity"]], f["rule"], f["where"]))
    report = {
        "tool": "save_schema_migration_validator",
        "version": "1.0.0",
        "input": args.spec.replace("\\", "/"),
        "summary": summary,
        "counts": {"error": len(errors), "warn": len(warns), "total": len(findings)},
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
