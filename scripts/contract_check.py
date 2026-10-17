#!/usr/bin/env python3
"""Contract check for the H1 to H7 handoff contracts (CTL-14, and CTL-11 for H5).

Subcommands:

    validate FILE [--contract H1..H7] [--manifest FILE] [--run-dir DIR]
        Check one contract file: the schema first, then the semantic rules.
        Exit 0 valid, 1 invalid, 2 usage.
    lint-schemas
        Every schema file uses only RS-1 keywords, the seven contract envelopes
        are identical, and the agent definition inside H2 equals
        agent-source.schema.json. Exit 0 or 1.
    payload-schema H<n>
        Print a self-contained, object-rooted payload schema for the
        --json-schema option of a headless run.

Semantic rules, run after the schema passes and recomputed, never trusted:

    X1 manifest_hash, when set, equals the SHA-256 of the --manifest file,
       taken over its bytes with CRLF line endings turned into LF. A set hash
       with no --manifest fails, because it cannot be verified; a null hash is
       skipped.
    X2 H7: the verdict is PASS exactly when every criterion result is pass
       and exactly when exit_code is 0. A verdict over zero criteria fails.
    X3 H6: every files[i].sha256 equals the hash of the file on disk; a path is
       read relative to the folder of the contract file, and a path that is
       absolute, has a colon in any part or has a .. part fails.
    X4 run_id equals the name of the run directory (--run-dir), and the
       contract file sits inside that directory.
    X5 a contract whose status is not ok carries a failed check or an evidence
       string; an ok contract carries no failed check.

A rule with nothing to check (X1 with a null hash, X4 without --run-dir) is
reported as skipped and never as passed. Nothing here blocks a running agent:
the check runs when a person or CI asks for it.

Python 3.8+ standard library only, no network, ASCII output.
"""

import argparse
import copy
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import schema_lite  # noqa: E402

DEFAULT_SCHEMAS_DIR = os.path.join(HERE, "harness", "schemas")
SCHEMA_URI = "https://json-schema.org/draft/2020-12/schema"
AGENT_SOURCE_FILE = "agent-source.schema.json"
CONTRACTS = (
    ("H1", "H1-component-inventory.schema.json"),
    ("H2", "H2-agent-spec-package.schema.json"),
    ("H3", "H3-prompt-package.schema.json"),
    ("H4", "H4-audit-verdict.schema.json"),
    ("H5", "H5-handoff-report.schema.json"),
    ("H6", "H6-executive-deliverable.schema.json"),
    ("H7", "H7-shipped-tree-verification.schema.json"),
)
CONTRACT_IDS = tuple(contract for contract, _ in CONTRACTS)
CONTRACT_FILE = dict(CONTRACTS)
ENVELOPE_REQUIRED = ["contract", "schema_version", "run_id", "producer", "created_at",
                     "manifest_hash", "status", "payload", "checks"]


class UsageError(Exception):
    """A bad argument: exit status 2."""


class SchemaFileError(Exception):
    """A schema file is missing, unreadable or outside RS-1."""


# --- output ---------------------------------------------------------------------

def _asc(text):
    return str(text).encode("ascii", "backslashreplace").decode("ascii")


def _out(text=""):
    sys.stdout.write(_asc(text) + "\n")


def _out_json(value, sort_keys=True, compact=False):
    if compact:
        text = json.dumps(value, sort_keys=sort_keys, separators=(",", ":"),
                          ensure_ascii=True)
    else:
        text = json.dumps(value, sort_keys=sort_keys, indent=2, ensure_ascii=True)
    sys.stdout.write(text + "\n")


# --- schema files ----------------------------------------------------------------

def load_contract_schema(schemas_dir, contract):
    """Load one contract schema and check that it is usable, or raise."""
    path = os.path.join(schemas_dir, CONTRACT_FILE[contract])
    try:
        schema = schema_lite.load_file(path)
    except schema_lite.LoadError as exc:
        raise SchemaFileError("cannot load the %s schema: %s" % (contract, exc))
    problems = schema_lite.schema_problems(schema)
    if problems:
        raise SchemaFileError("the %s schema is not usable, %s: %s"
                              % (contract, problems[0][0], problems[0][1]))
    if not isinstance(schema, dict):
        raise SchemaFileError("the %s schema must be an object" % contract)
    return schema


# --- semantic rules --------------------------------------------------------------

def _rule(rule, result, message=""):
    return {"rule": rule, "result": result, "message": message}


def _read_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def _file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def manifest_digest(data):
    """SHA-256 over the bytes with CRLF turned into LF (the X1 convention)."""
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def rule_x1(doc, manifest_path):
    declared = doc.get("manifest_hash")
    if declared is None:
        return _rule("X1", "skipped", "manifest_hash is null, so there is nothing to compare")
    if not manifest_path:
        return _rule("X1", "fail", "manifest_hash is set, so X1 needs --manifest FILE to "
                     "verify it and none was given")
    try:
        actual = manifest_digest(_read_bytes(manifest_path))
    except OSError as exc:
        return _rule("X1", "fail", "cannot read the manifest: %s" % (exc.strerror or exc))
    if actual != declared:
        return _rule("X1", "fail", "manifest_hash is %s but the manifest digest is %s"
                     % (declared, actual))
    return _rule("X1", "pass")


def rule_x2(doc):
    payload = doc["payload"]
    if not payload["criteria_results"]:
        return _rule("X2", "fail", "criteria_results is empty, so no criterion was verified "
                     "and the %s verdict has nothing behind it" % payload["verdict"])
    all_pass = all(item["result"] == "pass" for item in payload["criteria_results"])
    verdict_pass = payload["verdict"] == "PASS"
    problems = []
    if verdict_pass != all_pass:
        problems.append("verdict is %s but %s" % (
            payload["verdict"],
            "every criterion passed" if all_pass else "a criterion did not pass"))
    if verdict_pass != (payload["exit_code"] == 0):
        problems.append("verdict is %s but exit_code is %s"
                        % (payload["verdict"], payload["exit_code"]))
    if problems:
        return _rule("X2", "fail", "; ".join(problems))
    return _rule("X2", "pass")


def _path_in_folder(base, relative):
    """Join a contract-relative path to its folder; None when it escapes."""
    parts = relative.replace("\\", "/").split("/")
    if relative[:1] in ("/", "\\") or ".." in parts or any(":" in part for part in parts):
        return None
    kept = [part for part in parts if part not in ("", ".")]
    target = os.path.join(base, *kept) if kept else None
    return target if target and _is_inside(target, base) else None


def rule_x3(doc, base_dir):
    problems = []
    for index, entry in enumerate(doc["payload"]["files"]):
        label = "payload.files[%d]" % index
        target = _path_in_folder(base_dir, entry["path"])
        if target is None:
            problems.append("%s: path %s is not a plain relative path inside the "
                            "contract folder" % (label, ascii(entry["path"])))
            continue
        try:
            actual = _file_sha256(target)
        except OSError as exc:
            problems.append("%s: cannot read %s: %s"
                            % (label, ascii(entry["path"]), exc.strerror or exc))
            continue
        if actual != entry["sha256"]:
            problems.append("%s: sha256 differs from the file on disk (%s)" % (label, actual))
    if problems:
        return _rule("X3", "fail", "; ".join(problems))
    return _rule("X3", "pass")


def run_dir_name(text):
    """Last component of a directory given in a Windows or a POSIX form."""
    flat = os.path.abspath(text).replace("\\", "/")
    parts = [part for part in flat.split("/") if part]
    return parts[-1] if parts else ""


def _is_inside(path, folder):
    try:
        child = os.path.normcase(os.path.realpath(path))
        parent = os.path.normcase(os.path.realpath(folder))
        return os.path.commonpath([child, parent]) == parent
    except ValueError:
        return False


def rule_x4(doc, file_path, run_dir):
    if not run_dir:
        return _rule("X4", "skipped", "no --run-dir was given, so run_id was not compared "
                     "with a directory name")
    problems = []
    name = run_dir_name(run_dir)
    if doc["run_id"] != name:
        problems.append("run_id %s does not equal the run directory name %s"
                        % (ascii(doc["run_id"]), ascii(name)))
    if not _is_inside(file_path, run_dir):
        problems.append("the contract file is not inside the run directory")
    if problems:
        return _rule("X4", "fail", "; ".join(problems))
    return _rule("X4", "pass")


def rule_x5(doc):
    checks = doc["checks"]
    failed = [check for check in checks if check["result"] == "fail"]
    if doc["status"] == "ok":
        if failed:
            return _rule("X5", "fail", "status is ok but %d check(s) failed: %s" % (
                len(failed), ", ".join(ascii(check["name"]) for check in failed)))
        return _rule("X5", "pass")
    if failed or any(check["evidence"].strip() for check in checks):
        return _rule("X5", "pass")
    return _rule("X5", "fail", "status is %s but no check failed and no check carries "
                 "evidence" % doc["status"])


def _guarded(rule, function, *args):
    """Run one rule; a shape the rule cannot read is a failure, never a crash."""
    try:
        return function(*args)
    except (KeyError, TypeError, IndexError, AttributeError):
        return _rule(rule, "fail", "the contract does not hold the members this rule reads")


def semantic_checks(doc, contract, file_path, manifest_path, run_dir):
    """The X1 to X5 results that apply to this contract, in rule order."""
    results = [_guarded("X1", rule_x1, doc, manifest_path)]
    if contract == "H7":
        results.append(_guarded("X2", rule_x2, doc))
    if contract == "H6":
        base = os.path.dirname(os.path.abspath(file_path))
        results.append(_guarded("X3", rule_x3, doc, base))
    results.append(_guarded("X4", rule_x4, doc, file_path, run_dir))
    results.append(_guarded("X5", rule_x5, doc))
    return results


# --- validate --------------------------------------------------------------------

def _stop(verdict, stage, path, keyword, message):
    verdict["stage"] = stage
    verdict["errors"] = [{"path": path, "keyword": keyword, "message": message}]
    return verdict


def check_contract(args):
    """Run one validation and return the verdict object."""
    verdict = {"file": args.file, "contract": None, "valid": False, "stage": "load",
               "errors": [], "semantic": [], "truncated": False}
    try:
        doc = schema_lite.load_file(args.file)
    except schema_lite.LoadError as exc:
        return _stop(verdict, "load", "$", "load", str(exc))
    contract = args.contract
    if contract is None and isinstance(doc, dict) and isinstance(doc.get("contract"), str):
        contract = doc["contract"]
    if contract not in CONTRACT_FILE:
        return _stop(verdict, "schema", "$.contract", "contract",
                     "cannot select a schema, contract must be one of %s"
                     % ", ".join(CONTRACT_IDS))
    verdict["contract"] = contract
    try:
        schema = load_contract_schema(args.schemas_dir, contract)
    except SchemaFileError as exc:
        return _stop(verdict, "schema-file", "#", "schema", str(exc))
    errors = schema_lite.validate(doc, schema)
    if errors:
        verdict["stage"] = "schema"
        verdict["errors"] = [dict(error._asdict()) for error in errors]
        verdict["truncated"] = len(errors) >= schema_lite.MAX_ERRORS
        return verdict
    verdict["semantic"] = semantic_checks(doc, contract, args.file, args.manifest,
                                          args.run_dir)
    failed = any(item["result"] == "fail" for item in verdict["semantic"])
    verdict["stage"] = "semantic" if failed else "ok"
    verdict["valid"] = not failed
    return verdict


def cmd_validate(args):
    if not os.path.isfile(args.file):
        raise UsageError("no such file: %s" % args.file)
    verdict = check_contract(args)
    if args.json:
        _out_json(verdict)
    else:
        _out("CONTRACT CHECK: validate")
        _out("file: %s" % verdict["file"])
        _out("contract: %s" % (verdict["contract"] or "unknown"))
        _out("stage: %s" % verdict["stage"])
        for error in verdict["errors"]:
            _out("  %s [%s] %s" % (error["path"], error["keyword"], error["message"]))
        if verdict["truncated"]:
            _out("  (stopped at %d errors)" % schema_lite.MAX_ERRORS)
        for item in verdict["semantic"]:
            detail = ": %s" % item["message"] if item["message"] else ""
            _out("  %s %s%s" % (item["rule"], item["result"], detail))
        _out("RESULT: %s" % ("VALID" if verdict["valid"] else "INVALID"))
    return 0 if verdict["valid"] else 1


# --- lint-schemas ----------------------------------------------------------------

def _as_dict(value):
    return value if isinstance(value, dict) else {}


def envelope_of(schema):
    """The part of a contract schema that must be identical in all seven."""
    properties = dict(_as_dict(schema.get("properties")))
    properties.pop("contract", None)
    properties.pop("payload", None)
    return {
        "$schema": schema.get("$schema"),
        "type": schema.get("type"),
        "additionalProperties": schema.get("additionalProperties"),
        "required": schema.get("required"),
        "properties": properties,
        "$defs.check": _as_dict(schema.get("$defs")).get("check"),
    }


def first_difference(left, right, path):
    """Path of the first difference between two JSON values, or None."""
    if isinstance(left, dict) and isinstance(right, dict):
        for key in sorted(set(left) | set(right)):
            where = "%s.%s" % (path, key)
            if key not in left or key not in right:
                return where
            found = first_difference(left[key], right[key], where)
            if found:
                return found
        return None
    if json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True):
        return None
    return path


def _lint_contract_files(loaded, problems):
    reference = None
    for contract in CONTRACT_IDS:
        name = CONTRACT_FILE[contract]
        schema = loaded.get(name)
        if not isinstance(schema, dict):
            continue
        found = problems[name]
        if schema.get("$schema") != SCHEMA_URI:
            found.append("$schema must be %s" % SCHEMA_URI)
        if schema.get("type") != "object":
            found.append("the root must have type object (the headless flags need an "
                         "object root)")
        if schema.get("required") != ENVELOPE_REQUIRED:
            found.append("required must list the nine envelope members, in order: %s"
                         % ", ".join(ENVELOPE_REQUIRED))
        if schema.get("additionalProperties") is not False:
            found.append("the root must set additionalProperties to false")
        properties = _as_dict(schema.get("properties"))
        if properties.get("contract") != {"const": contract}:
            found.append("properties.contract must be const %s" % contract)
        if _as_dict(properties.get("payload")).get("type") != "object":
            found.append("properties.payload must have type object")
        if reference is None:
            reference = (contract, envelope_of(schema))
        else:
            where = first_difference(reference[1], envelope_of(schema), "envelope")
            if where:
                found.append("envelope differs from %s at %s" % (reference[0], where))


def _lint_agent_definition(loaded, problems):
    name = CONTRACT_FILE["H2"]
    h2 = loaded.get(name)
    source = loaded.get(AGENT_SOURCE_FILE)
    if not isinstance(h2, dict) or not isinstance(source, dict):
        return
    expected = dict((key, value) for key, value in source.items()
                    if key not in ("$schema", "$id"))
    agent = _as_dict(h2.get("$defs")).get("agent")
    where = first_difference(expected, agent, "agent") if isinstance(agent, dict) else "agent"
    if where:
        problems[name].append("the agent definition differs from %s at %s"
                              % (AGENT_SOURCE_FILE, where))
    payload = _as_dict(_as_dict(h2.get("properties")).get("payload"))
    if _as_dict(payload.get("properties")).get("agent") != {"$ref": "#/$defs/agent"}:
        problems[name].append("properties.payload.properties.agent must be a $ref "
                              "to #/$defs/agent")


def lint_directory(directory):
    """Problems per schema file name, for every schema file and every expected one."""
    problems = {}
    loaded = {}
    for name in sorted(os.listdir(directory)):
        if not name.endswith(".schema.json"):
            continue
        problems[name] = []
        try:
            schema = schema_lite.load_file(os.path.join(directory, name))
        except schema_lite.LoadError as exc:
            problems[name].append(str(exc))
            continue
        loaded[name] = schema
        for where, message in schema_lite.schema_problems(schema):
            problems[name].append("%s: %s" % (where, message))
    for name in [AGENT_SOURCE_FILE] + [CONTRACT_FILE[c] for c in CONTRACT_IDS]:
        if name not in problems:
            problems[name] = ["file is missing"]
    _lint_contract_files(loaded, problems)
    _lint_agent_definition(loaded, problems)
    return problems


def cmd_lint_schemas(args):
    if not os.path.isdir(args.schemas_dir):
        raise UsageError("no such directory: %s" % args.schemas_dir)
    problems = lint_directory(args.schemas_dir)
    total = sum(len(found) for found in problems.values())
    if args.json:
        _out_json({"passed": total == 0, "problems": total, "files": [
            {"file": name, "passed": not problems[name], "problems": problems[name]}
            for name in sorted(problems)]})
    else:
        _out("CONTRACT CHECK: lint-schemas")
        for name in sorted(problems):
            _out("[%s] %s" % ("FAIL" if problems[name] else "PASS", name))
            for message in problems[name]:
                _out("       %s" % message)
        _out("Files: %d   Problems: %d" % (len(problems), total))
        _out("RESULT: %s" % ("PASS" if total == 0 else "FAIL"))
    return 0 if total == 0 else 1


# --- payload-schema --------------------------------------------------------------

def _refs_in(node, found):
    """Collect the definition names that a schema fragment references."""
    if isinstance(node, dict):
        name = schema_lite.ref_name(node.get("$ref"))
        if name:
            found.add(name)
        for value in node.values():
            _refs_in(value, found)
    elif isinstance(node, list):
        for value in node:
            _refs_in(value, found)


def build_payload_schema(contract, schema):
    """A self-contained, object-rooted schema of the payload member only."""
    payload = _as_dict(_as_dict(schema.get("properties")).get("payload"))
    if payload.get("type") != "object":
        raise SchemaFileError("the %s payload schema is not object-rooted" % contract)
    built = {"$schema": SCHEMA_URI,
             "$id": "%s/payload" % schema.get("$id", contract),
             "title": "%s payload" % schema.get("title", contract)}
    for key, value in copy.deepcopy(payload).items():
        built.setdefault(key, value)
    definitions = _as_dict(schema.get("$defs"))
    needed = set()
    pending = set()
    _refs_in(payload, pending)
    while pending:
        name = pending.pop()
        if name not in needed:
            needed.add(name)
            _refs_in(definitions[name], pending)
    if needed:
        built["$defs"] = dict((name, copy.deepcopy(definitions[name]))
                              for name in sorted(needed))
    return built


def cmd_payload_schema(args):
    try:
        schema = load_contract_schema(args.schemas_dir, args.contract)
        built = build_payload_schema(args.contract, schema)
    except SchemaFileError as exc:
        sys.stderr.write(_asc("payload-schema: %s" % exc) + "\n")
        return 1
    _out_json(built, sort_keys=False, compact=args.json)
    return 0


# --- command line ----------------------------------------------------------------

def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true",
                        help="emit machine-readable JSON (payload-schema: one compact line)")
    common.add_argument("--schemas-dir", default=DEFAULT_SCHEMAS_DIR, metavar="DIR",
                        help="folder holding the *.schema.json files "
                             "(default: scripts/harness/schemas)")
    parser = argparse.ArgumentParser(
        description="Validate H1 to H7 contract files, lint the contract schemas "
                    "and print payload schemas for headless runs.",
        epilog="Exit status: 0 valid, 1 invalid or problems found, 2 usage error.")
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")
    commands.required = True

    validate = commands.add_parser(
        "validate", parents=[common], help="check one contract file (schema, then X1 to X5)")
    validate.add_argument("file", metavar="FILE", help="the contract JSON file")
    validate.add_argument("--contract", choices=CONTRACT_IDS,
                          help="the contract to check against (default: the file's own)")
    validate.add_argument("--manifest", metavar="FILE",
                          help="the approved manifest, for rule X1")
    validate.add_argument("--run-dir", metavar="DIR",
                          help="the run directory the file sits in, for rule X4")
    validate.set_defaults(func=cmd_validate)

    lint = commands.add_parser(
        "lint-schemas", parents=[common],
        help="check that the schemas use only RS-1 and agree with each other")
    lint.set_defaults(func=cmd_lint_schemas)

    payload = commands.add_parser(
        "payload-schema", parents=[common],
        help="print a self-contained object-rooted payload schema")
    payload.add_argument("contract", choices=CONTRACT_IDS, help="the contract, H1 to H7")
    payload.set_defaults(func=cmd_payload_schema)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except UsageError as exc:
        sys.stderr.write(_asc("contract_check: %s" % exc) + "\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
