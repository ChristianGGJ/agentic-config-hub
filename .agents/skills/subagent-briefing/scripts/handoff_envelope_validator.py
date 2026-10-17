#!/usr/bin/env python3
"""Validate the return envelope a delegated child ends its handoff with.

A report must contain exactly one fenced json block carrying "envelope_version"; a raw .json file is
accepted as the envelope itself. The envelope is checked for shape (ENV001) and for internal
consistency (ENV002-ENV010). A PASS proves the shape and the consistency of the report, never the
truth of the work: the parent still re-runs the spec's acceptance command and derives the touched
files from its own git snapshot.

Exit codes: 0 PASS, 1 findings, 2 usage, input, or extraction error (no envelope, two envelopes,
malformed JSON, an unclosed fence). Python 3.8+ standard library only; offline.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import briefing_lib as lib  # noqa: E402

DEFAULT_CONFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                              "assets", "briefing-config.hub.json")
EXIT_CONDITIONS = ("max_iterations", "no_progress", "oscillation", "budget", "success_predicate", "escalation_trigger")
RULES = [
    ("ENV001", "schema", "a required field is missing or has the wrong type, value or shape; an unknown field"),
    ("ENV002", "success claim", "success_predicate fired while deviations is not empty"),
    ("ENV003", "success claim", "success_predicate fired while a dod_rows result is FAIL or no entry is PASS; dod rows differ from --expect-dod-rows"),
    ("ENV004", "success claim", "success_predicate fired while checks_run is empty or a check's exit_code differs from expected_exit_code"),
    ("ENV005", "path safety", "a files_written path is not canonical or lies under a protected path of the configuration"),
    ("ENV006", "authority", "files listed below phase 4, by a read-only role, or outside the producer's lane (lanes read under --root; files listed while the lanes source cannot be read: lane check impossible), or beyond --expect-phase; producer or work_item differ from --expect-*"),
    ("ENV007", "checksum", "[needs --root] a files_written path is missing under root or its sha256 differs"),
    ("ENV008", "paths", "duplicate path in files_written"),
    ("ENV009", "dod", "a dod_rows entry is NOT_APPLICABLE without a reason"),
    ("ENV010", "secrets", "a secret-shaped value or key anywhere in the envelope"),
]
FIELDS = {
    "envelope_version": str, "work_item": str, "producer": str, "recipient": str, "phase_reached": int,
    "exit_condition_fired": str, "files_written": list, "checks_run": list, "dod_rows": list,
    "deviations": list, "open_risks": list, "awaiting_human_order": list,
}
OPTIONAL = {"trajectory_ref": str}
ITEMS = {
    "files_written": ({"path": str, "sha256": str}, {}),
    "checks_run": ({"command": str, "exit_code": int, "expected_exit_code": int}, {}),
    "dod_rows": ({"row": str, "result": str}, {"reason": str}),
    "open_risks": ({"risk": str, "severity": str, "owner": str}, {}),
    "awaiting_human_order": ({"action": str, "rollback": str}, {}),
}
SECRET_VALUES = [
    re.compile(r"AKIA[0-9A-Z]{16}"), re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"), re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\."),
]
SECRET_KEYS = re.compile(r"^(password|passwd|secret|api[_-]?key|access[_-]?token|private[_-]?key|token)$", re.I)


class ExtractionError(Exception):
    pass


def no_duplicate_keys(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise ExtractionError("duplicate key %s in the envelope" % key)
        seen[key] = value
    return seen


def extract(text, raw_json):
    """Return the envelope dict; raise ExtractionError on zero, two or malformed envelopes."""
    if raw_json:
        try:
            value = json.loads(text, object_pairs_hook=no_duplicate_keys)
        except ValueError as exc:
            raise ExtractionError("malformed JSON: %s" % exc)
        if not isinstance(value, dict):
            raise ExtractionError("the JSON file is not an object")
        return value
    blocks = []
    lines = text.split("\n")
    index = 0
    while index < len(lines):
        if re.match(r"^\s*```json\s*$", lines[index]):
            start = index
            index += 1
            body = []
            while index < len(lines) and not re.match(r"^\s*```\s*$", lines[index]):
                body.append(lines[index])
                index += 1
            if index >= len(lines):
                raise ExtractionError("unclosed json fence opened at line %d" % (start + 1))
            if '"envelope_version"' in "\n".join(body):
                blocks.append((start, index, "\n".join(body)))
        index += 1
    if not blocks:
        raise ExtractionError("no fenced json block carrying envelope_version")
    if len(blocks) > 1:
        raise ExtractionError("%d envelopes found; a report carries exactly one" % len(blocks))
    start, end, body = blocks[0]
    outside = "\n".join(lines[:start] + lines[end + 1:])
    if '"envelope_version"' in outside:
        raise ExtractionError('the key "envelope_version" appears outside the envelope block')
    try:
        value = json.loads(body, object_pairs_hook=no_duplicate_keys)
    except ValueError as exc:
        raise ExtractionError("malformed JSON in the envelope: %s" % exc)
    if not isinstance(value, dict):
        raise ExtractionError("the envelope is not a JSON object")
    return value


def walk_strings(value, path="$"):
    if isinstance(value, dict):
        for key, item in value.items():
            yield path + "." + str(key), str(key), None
            for found in walk_strings(item, path + "." + str(key)):
                yield found
    elif isinstance(value, list):
        for position, item in enumerate(value):
            for found in walk_strings(item, "%s[%d]" % (path, position)):
                yield found
    elif isinstance(value, str):
        yield path, None, value


def validate(env, config, root, expect_producer, expect_work_item, expect_phase=None, expect_dod_rows=None):
    findings = []

    def add(rule, detail):
        findings.append({"rule": rule, "detail": detail})

    for key, kind in FIELDS.items():
        if key not in env:
            add("ENV001", "missing field %s" % key)
        elif not isinstance(env[key], kind) or (kind is int and isinstance(env[key], bool)):
            add("ENV001", "field %s must be %s" % (key, kind.__name__))
    for key in env:
        if key not in FIELDS and key not in OPTIONAL:
            add("ENV001", "unknown field %s" % key)
    if env.get("envelope_version") not in (None, "1.0") and isinstance(env.get("envelope_version"), str):
        add("ENV001", "envelope_version must be 1.0")
    if isinstance(env.get("producer"), str) and not re.match(config["agent_name_pattern"], env["producer"]):
        add("ENV001", "producer %s does not match the agent name pattern" % env["producer"])
    if isinstance(env.get("work_item"), str) and not re.match(config["work_item_pattern"], env["work_item"]):
        add("ENV001", "work_item %s does not match %s" % (env["work_item"], config["work_item_pattern"]))
    if isinstance(env.get("recipient"), str) and env["recipient"] not in config["recipients"]:
        add("ENV001", "recipient %s is not one of %s" % (env["recipient"], ", ".join(config["recipients"])))
    phase = env.get("phase_reached")
    if isinstance(phase, int) and not isinstance(phase, bool) and not 1 <= phase <= 5:
        add("ENV001", "phase_reached must be 1 to 5")
    fired = env.get("exit_condition_fired")
    if isinstance(fired, str) and fired not in EXIT_CONDITIONS:
        add("ENV001", "exit_condition_fired %s is not a canonical exit condition" % fired)
    for key, (required, optional) in ITEMS.items():
        values = env.get(key) if isinstance(env.get(key), list) else []
        for position, item in enumerate(values):
            where = "%s[%d]" % (key, position)
            if not isinstance(item, dict):
                add("ENV001", "%s must be an object" % where)
                continue
            for field, kind in required.items():
                if field not in item or not isinstance(item[field], kind) or isinstance(item[field], bool) or \
                        (kind is str and not item[field].strip()):
                    add("ENV001", "%s.%s missing or not a non-empty %s" % (where, field, kind.__name__))
            for field in item:
                if field not in required and field not in optional:
                    add("ENV001", "%s has unknown field %s" % (where, field))
            if key == "dod_rows":
                if isinstance(item.get("result"), str) and item["result"] not in ("PASS", "FAIL", "NOT_APPLICABLE"):
                    add("ENV001", "%s.result must be PASS, FAIL or NOT_APPLICABLE" % where)
                if isinstance(item.get("row"), str) and not re.match(config["dod_row_pattern"], item["row"]):
                    add("ENV001", "%s.row %s does not match %s" % (where, item["row"], config["dod_row_pattern"]))
                if item.get("result") == "NOT_APPLICABLE" and not str(item.get("reason", "")).strip():
                    add("ENV009", "%s is NOT_APPLICABLE without a reason" % where)
            if key == "open_risks" and isinstance(item.get("severity"), str) and \
                    item["severity"] not in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
                add("ENV001", "%s.severity must be CRITICAL, HIGH, MEDIUM or LOW" % where)
            if key == "files_written" and isinstance(item.get("sha256"), str) and \
                    not re.match(r"^[0-9a-f]{64}$", item["sha256"]):
                add("ENV001", "%s.sha256 is not 64 lowercase hex characters" % where)
    if isinstance(env.get("deviations"), list):
        for position, item in enumerate(env["deviations"]):
            if not isinstance(item, str) or not item.strip():
                add("ENV001", "deviations[%d] must be a non-empty string" % position)

    files = [f for f in env.get("files_written") or [] if isinstance(f, dict) and isinstance(f.get("path"), str)] \
        if isinstance(env.get("files_written"), list) else []
    checks = env.get("checks_run") if isinstance(env.get("checks_run"), list) else []
    dods = env.get("dod_rows") if isinstance(env.get("dod_rows"), list) else []
    if fired == "success_predicate":
        if env.get("deviations"):
            add("ENV002", "success_predicate with %d deviation(s)" % len(env["deviations"]))
        results = [d.get("result") for d in dods if isinstance(d, dict)]
        if "FAIL" in results or "PASS" not in results:
            add("ENV003", "success_predicate with dod results %s" % (sorted(set(results)) or "none"))
        failing = [c.get("command") for c in checks if isinstance(c, dict)
                   and c.get("exit_code") != c.get("expected_exit_code")]
        if not checks or failing:
            add("ENV004", "success_predicate with %s" % ("no checks" if not checks else "failing checks: %s" % failing))
    if expect_dod_rows is not None:
        rows = [d.get("row") for d in dods if isinstance(d, dict)]
        missing = [r for r in expect_dod_rows if r not in rows]
        extra = [r for r in rows if r not in expect_dod_rows]
        if missing or extra:
            add("ENV003", "dod rows differ from the spec's criteria: missing %s, extra %s" % (missing or "-", extra or "-"))

    protected = config["protected_paths"]
    seen = set()
    for item in files:
        path = item["path"]
        problem = lib.canonical_path_problem(path)
        if problem:
            add("ENV005", "%s: %s" % (lib.ascii_safe(path), problem))
        else:
            lowered = path.lower()
            if any(lowered == p.lower() or lowered.startswith(p.lower() + "/") for p in protected):
                add("ENV005", "%s lies under a protected path" % path)
            if os.path.basename(path).lower().startswith(".env"):
                add("ENV005", "%s is an environment file" % path)
        if path in seen:
            add("ENV008", "duplicate path %s" % path)
        seen.add(path)
        if root and not problem:
            full = os.path.join(root, *path.split("/"))
            if not os.path.isfile(full):
                add("ENV007", "%s is missing under root" % path)
            elif isinstance(item.get("sha256"), str) and lib.sha256_file(full) != item["sha256"]:
                add("ENV007", "%s sha256 differs from the file under root" % path)

    if files and isinstance(phase, int) and phase < 4:
        add("ENV006", "%d file(s) listed with phase_reached %d" % (len(files), phase))
    producer = env.get("producer")
    lanes_text = None
    if files and isinstance(producer, str) and root:
        lanes_text, _ = lib.section_from_source(root, config["sources"]["lanes"])
    if files and isinstance(producer, str) and lanes_text is None:
        add("ENV006", "lane check impossible: the lanes source %s cannot be read under the root" % config["sources"]["lanes"]["file"])
    elif files and isinstance(producer, str):
        lane = lib.parse_lanes(lanes_text or "", config["agent_name_pattern"]).get(producer)
        own_text, _ = lib.section_from_source(root, config["sources"]["ownership"])
        owned = lib.parse_ownership(own_text, config["agent_name_pattern"]).get(producer, set())
        if lane is not None and lane["read_only"]:
            add("ENV006", "read-only role %s lists %d file(s)" % (producer, len(files)))
        elif lane is None and lanes_text:
            add("ENV006", "%s has no lane and lists %d file(s)" % (producer, len(files)))
        elif lane is not None:
            for item in files:
                if not lib.canonical_path_problem(item["path"]) and not lib.path_in_lane(item["path"], lane, owned):
                    add("ENV006", "%s is outside the lane of %s" % (item["path"], producer))
    if expect_producer and producer != expect_producer:
        add("ENV006", "producer %s, expected %s" % (producer, expect_producer))
    if expect_work_item and env.get("work_item") != expect_work_item:
        add("ENV006", "work_item %s, expected %s" % (env.get("work_item"), expect_work_item))
    if expect_phase is not None:
        if isinstance(phase, int) and phase > expect_phase:
            add("ENV006", "phase_reached %d beyond the briefed phase %d" % (phase, expect_phase))
        if files and expect_phase != 4:
            add("ENV006", "%d file(s) listed by a child briefed for phase %d" % (len(files), expect_phase))

    for where, key, value in walk_strings(env):
        if key is not None and SECRET_KEYS.match(key):
            add("ENV010", "secret-shaped key at %s" % where)
        if value is not None and any(p.search(value) for p in SECRET_VALUES):
            add("ENV010", "secret-shaped value at %s" % where)
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate a child's return envelope (ENV001-ENV010).")
    parser.add_argument("report", nargs="?", help="report file (.md with one json envelope, or a raw .json), or - for stdin")
    parser.add_argument("--config", default=DEFAULT_CONFIG, help="briefing configuration JSON (default: the hub config in assets/)")
    parser.add_argument("--root", default=".", help="repository root for ENV007 checksums and the read-only check of ENV006 (default: .)")
    parser.add_argument("--expect-phase", type=int, choices=[1, 2, 3, 4, 5], help="the phase the parent briefed (ENV006)")
    parser.add_argument("--expect-dod-rows", help="comma-separated acceptance ids of the spec, e.g. A1,A2,A3 (ENV003)")
    parser.add_argument("--expect-producer", help="the role the parent briefed (ENV006)")
    parser.add_argument("--expect-work-item", help="the work item the parent briefed (ENV006)")
    parser.add_argument("--expect-rules", help="JSON file of pinned per-rule finding counts; exit 0 only when they match")
    parser.add_argument("--list-rules", action="store_true", help="print the rule table and exit")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)
    if args.list_rules:
        if args.report or args.root != "." or args.expect_producer or args.expect_work_item or args.expect_rules \
                or args.expect_phase or args.expect_dod_rows:
            sys.stderr.write("ERROR: --list-rules takes no run arguments\n")
            return 2
        if args.json:
            print(json.dumps([{"id": r[0], "area": r[1], "checks": r[2]} for r in RULES], indent=2))
        else:
            for rule in RULES:
                print("%-7s %-14s %s" % rule)
        return 0
    if not args.report:
        sys.stderr.write("ERROR: a report file or - is required\n")
        return 2
    try:
        config = lib.load_config(args.config)
        if args.report == "-":
            text = sys.stdin.buffer.read().decode("utf-8").replace("\r\n", "\n")
            raw = False
        else:
            text = lib.read_text(args.report)
            raw = args.report.lower().endswith(".json")
        if not text.strip():
            raise ExtractionError("the report is empty")
        env = extract(text, raw)
    except ExtractionError as exc:
        sys.stderr.write("MALFORMED: %s\n" % lib.ascii_safe(str(exc)))
        if args.json:
            print(json.dumps({"verdict": "MALFORMED", "reason": str(exc)}, indent=2))
        return 2
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        sys.stderr.write("ERROR: %s\n" % lib.ascii_safe(str(exc)))
        return 2
    dod_rows = [r.strip() for r in args.expect_dod_rows.split(",") if r.strip()] if args.expect_dod_rows else None
    findings = validate(env, config, os.path.abspath(args.root), args.expect_producer, args.expect_work_item,
                        args.expect_phase, dod_rows)
    counts = {}
    for item in findings:
        counts[item["rule"]] = counts.get(item["rule"], 0) + 1
    if args.expect_rules:
        with open(args.expect_rules, "rb") as handle:
            expected = json.loads(handle.read().decode("utf-8"))
        match = counts == expected
        print("PINNED %s: got %s, expected %s" % ("MATCH" if match else "MISMATCH",
                                                 json.dumps(counts, sort_keys=True), json.dumps(expected, sort_keys=True)))
        return 0 if match else 1
    verdict = "FAIL" if findings else "PASS"
    if args.json:
        print(json.dumps({"verdict": verdict, "counts": counts, "findings": findings}, indent=2))
    else:
        for item in findings:
            print("%-7s %s" % (item["rule"], lib.ascii_safe(item["detail"])))
        print("VERDICT: %s (%d finding(s))" % (verdict, len(findings)))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
