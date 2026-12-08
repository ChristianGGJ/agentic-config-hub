#!/usr/bin/env python3
"""Tests for scripts/harness_parity_check.py (plan task t-2-2-3, design-toolchain.md 3.4).

Test ids follow design-toolchain.md section 3.4:

    TP-01 pristine fixture set: pass
    TP-02 P1: an orphan output, and a source with one output missing
    TP-03 P2: one byte changed in either output; a stale report
    TP-04 P3: the description or a shared body line differs between the two files
    TP-05 P4 (the CTL-20 acceptance test): maxTurns deleted from the Claude Code file,
          then the report line deleted for a recorded field: both fail
    TP-06 P5: a tool added by hand to the Antigravity file
    TP-07 P6, P7, P8: a report mismatch, a missing skill folder, the catalog file present
    TP-08 P9: a discovery agent given Edit in the output
    TP-09 P10, P11: a hook entry or allowManagedPermissionRulesOnly in the managed
          template; a requiredMinimumVersion that differs from the floor; a profile
          floor edited
    TP-10 scope: a hand-written agent file without the provenance comment fails neither
          P1 nor P7, and a template without requiredMinimumVersion passes P10
    TP-11 no vacuous pass: an empty declared set and a declared folder with no agent
          each exit 1 with agents_checked 0; the committed fixture set passes with
          agents_checked above 0, and that is the run CI makes

Fixture set (tests/fixtures/harness/). It holds no folder named .claude, .agents or
.gemini, because Claude Code loads a nested .claude/skills folder when a file in it is
first read: the compiled outputs are stored as compiled/claude, compiled/agents and
compiled/scripts, and every test copies them into a tempfile root with the dot names.
The deliberate defects are data (defects.json): a list of operations applied to a fresh
copy of the pristine set, with the rules each defect must fail.

Regenerate compiled/ after a deliberate compiler change: compile sources/ with
`agent_compiler.py --sources sources --all --root <scratch> --skills-dir skills`, then
copy <scratch>/.claude, <scratch>/.agents and <scratch>/scripts to compiled/claude,
compiled/agents and compiled/scripts. test_stored_tree_is_a_fresh_compile fails until
the stored tree equals a fresh compile.

Line endings. tests/fixtures/harness/.gitattributes sets `* -text`, so a checkout never
converts a fixture file: the report records the sha256 of every registered skill file,
and a converted file would read as drift.

Every run uses a scratch root, never the repository. Python 3.8+ standard library only.
"""

import ast
import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import harness_parity_check as hpc  # noqa: E402

CLI = os.path.join(SCRIPTS_DIR, "harness_parity_check.py")
COMPILER = os.path.join(SCRIPTS_DIR, "agent_compiler.py")
FIXTURES = os.path.join(REPO_ROOT, "tests", "fixtures", "harness")
SOURCES = os.path.join(FIXTURES, "sources")
SKILLS = os.path.join(FIXTURES, "skills")
COMPILED = os.path.join(FIXTURES, "compiled")
HUB_AGENTS = os.path.join(REPO_ROOT, ".claude", "agents")
CATALOG = os.path.join(REPO_ROOT, ".gemini", "compiled_subagents.json")
STORED_NAMES = {"claude": ".claude", "agents": ".agents", "gemini": ".gemini"}
AGENT_COUNT = 6


def read_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def write_bytes(path, data):
    directory = os.path.dirname(path)
    if directory and not os.path.isdir(directory):
        os.makedirs(directory)
    with open(path, "wb") as handle:
        handle.write(data)


def tree(root):
    found = {}
    for base, _, files in os.walk(root):
        for name in files:
            full = os.path.join(base, name)
            found[os.path.relpath(full, root).replace(os.sep, "/")] = read_bytes(full)
    return found


def load_defects():
    with open(os.path.join(FIXTURES, "defects.json"), "rb") as handle:
        return json.loads(handle.read().decode("ascii"))


DEFECTS = load_defects()


def apply_ops(work, ops):
    """Apply the operations of one defect case to a scratch copy of the fixture set."""
    for op in ops:
        kind = op["op"]
        path = os.path.join(work, *op["path"].split("/")) if "path" in op else None
        if kind == "replace":
            text = read_bytes(path).decode("ascii").replace("\r\n", "\n")
            if text.count(op["old"]) != 1:
                raise AssertionError("%s: the text to replace occurs %d times in %s"
                                     % (op["op"], text.count(op["old"]), op["path"]))
            write_bytes(path, text.replace(op["old"], op["new"]).encode("ascii"))
        elif kind == "delete":
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
        elif kind == "copy":
            shutil.copy2(os.path.join(work, *op["from"].split("/")),
                         os.path.join(work, *op["to"].split("/")))
        elif kind == "write":
            write_bytes(path, op["text"].encode("ascii"))
        elif kind == "crlf":
            data = read_bytes(path).replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
            write_bytes(path, data)
        elif kind == "json":
            doc = json.loads(read_bytes(path).decode("ascii"))
            node = doc
            for key in op["keys"][:-1]:
                node = node[key]
            if op.get("delete"):
                del node[op["keys"][-1]]
            else:
                node[op["keys"][-1]] = op["set"]
            write_bytes(path, (json.dumps(doc, indent=2, sort_keys=True, ensure_ascii=True)
                               + "\n").encode("ascii"))
        else:
            raise AssertionError("unknown operation %s" % kind)


def run_main(argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = hpc.main(list(argv))
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def base_args(work, templates=True):
    args = ["--sources", os.path.join(work, "sources"), "--skills-dir",
            os.path.join(work, "skills"), "--root", os.path.join(work, "root")]
    if templates:
        args += ["--templates", os.path.join(work, "templates"), "--floors",
                 os.path.join(work, "version-floors.json"),
                 "--profile", "claude-code=" + os.path.join(work, "profiles", "claude-code.md"),
                 "--profile", "antigravity=" + os.path.join(work, "profiles",
                                                            "antigravity.md")]
    return args


def stored_args():
    return ["--sources", SOURCES, "--skills-dir", SKILLS, "--stored-root", COMPILED,
            "--templates", os.path.join(FIXTURES, "templates"),
            "--floors", os.path.join(FIXTURES, "version-floors.json"),
            "--profile", "claude-code=" + os.path.join(FIXTURES, "profiles", "claude-code.md"),
            "--profile", "antigravity=" + os.path.join(FIXTURES, "profiles",
                                                       "antigravity.md")]


class ParityCase(unittest.TestCase):
    """Base class: scratch copies of the fixture set and a guard on the hub folders."""

    @classmethod
    def setUpClass(cls):
        cls.hub_before = cls.hub_state()

    @classmethod
    def tearDownClass(cls):
        assert cls.hub_state() == cls.hub_before, "a test touched the hub discovery folders"

    @staticmethod
    def hub_state():
        agents = hashlib.sha256(repr(sorted((k, hashlib.sha256(v).hexdigest())
                                            for k, v in tree(HUB_AGENTS).items()))
                                .encode("ascii")).hexdigest() if os.path.isdir(HUB_AGENTS) \
            else None
        catalog = hashlib.sha256(read_bytes(CATALOG)).hexdigest() \
            if os.path.isfile(CATALOG) else None
        return (agents, os.path.exists(os.path.join(REPO_ROOT, ".agents")),
                os.path.exists(os.path.join(REPO_ROOT, ".claude", "skills")), catalog)

    def make_work(self):
        work = tempfile.mkdtemp(prefix="harness-parity-test-")
        self.addCleanup(shutil.rmtree, work, True)
        for name in ("sources", "skills", "templates", "profiles"):
            shutil.copytree(os.path.join(FIXTURES, name), os.path.join(work, name))
        shutil.copy2(os.path.join(FIXTURES, "version-floors.json"), work)
        root = os.path.join(work, "root")
        os.makedirs(root)
        for name in sorted(os.listdir(COMPILED)):
            source = os.path.join(COMPILED, name)
            target = os.path.join(root, STORED_NAMES.get(name, name))
            if os.path.isdir(source):
                shutil.copytree(source, target)
            else:
                shutil.copy2(source, target)
        return work

    def scratch(self):
        path = tempfile.mkdtemp(prefix="harness-parity-test-")
        self.addCleanup(shutil.rmtree, path, True)
        return path

    def check(self, work, extra=(), templates=True, allow_skip=None):
        skip = (not templates) if allow_skip is None else allow_skip
        argv = base_args(work, templates) + list(extra) + (["--allow-skip"] if skip else [])
        code, out, _ = run_main(argv + ["--json"])
        return code, json.loads(out)

    def describe(self, data):
        return json.dumps(data["failures"][:6], indent=1)

    def assert_defect(self, case):
        work = self.make_work()
        apply_ops(work, case["ops"])
        code, data = self.check(work)
        failed = set(item["rule"] for item in data["failures"])
        self.assertEqual(code, 1, "%s must exit 1" % case["id"])
        self.assertFalse(data["passed"])
        for rule in case["fails"]:
            self.assertIn(rule, failed, "%s must fail %s; failures: %s"
                          % (case["id"], rule, self.describe(data)))
        if case["agent"]:
            self.assertTrue(any(item["rule"] in case["fails"] and item["agent"] == case["agent"]
                                for item in data["failures"]),
                            "%s must name the agent %s; failures: %s"
                            % (case["id"], case["agent"], self.describe(data)))
        if "contains" in case:
            self.assertTrue(any(item["rule"] == case["contains"]["rule"]
                                and case["contains"]["text"] in item["actual"]
                                for item in data["failures"]),
                            "%s must say %r; failures: %s"
                            % (case["id"], case["contains"]["text"], self.describe(data)))

    def run_cases(self, tp):
        cases = [item for item in DEFECTS["cases"] if item["tp"] == tp]
        self.assertTrue(cases, "no defect case is tagged %s" % tp)
        for case in cases:
            with self.subTest(case=case["id"]):
                self.assert_defect(case)
        return cases


class ParityTests(ParityCase):

    def test_tp01_pristine_fixture_passes(self):
        work = self.make_work()
        code, data = self.check(work)
        self.assertEqual(data["failures"], [])
        self.assertEqual((code, data["passed"]), (0, True))
        self.assertEqual(data["agents_checked"], AGENT_COUNT)
        self.assertEqual(data["warnings"], [])

    def test_tp02_p1_completeness(self):
        cases = self.run_cases("TP-02")
        self.assertEqual(sorted(item["id"] for item in cases),
                         ["p1-missing-antigravity-output", "p1-missing-claude-output",
                          "p1-orphan-antigravity", "p1-orphan-claude"])

    def test_tp03_p2_freshness(self):
        self.run_cases("TP-03")

    def test_tp04_p3_shared_fields(self):
        self.run_cases("TP-04")

    def test_tp05_p4_field_accounting(self):
        self.run_cases("TP-05")

    def test_tp05_ctl20_acceptance(self):
        """Both halves of the acceptance test fail, each by P4, and a pristine run does not."""
        work = self.make_work()
        self.assertEqual(self.check(work)[0], 0)
        first = [item for item in DEFECTS["cases"] if item["id"] == "p4-maxturns-deleted"][0]
        second = [item for item in DEFECTS["cases"] if item["id"] == "p4-report-line-deleted"][0]
        for case in (first, second):
            work = self.make_work()
            apply_ops(work, case["ops"])
            code, data = self.check(work)
            self.assertEqual(code, 1)
            hits = [item for item in data["failures"] if item["rule"] == "P4"]
            self.assertTrue(hits, self.describe(data))
        work = self.make_work()
        apply_ops(work, first["ops"])
        _, data = self.check(work)
        self.assertTrue(any(item["rule"] == "P4" and item["field"] == "limits.max_turns"
                            and item["harness"] == "claude-code" for item in data["failures"]))

    def test_tp06_p5_tool_equivalence(self):
        self.run_cases("TP-06")

    def test_tp07_p6_p7_p8(self):
        cases = self.run_cases("TP-07")
        self.assertEqual(set(rule for item in cases for rule in item["fails"]),
                         set(["P6", "P7", "P8"]))

    def test_tp08_p9_role_invariants(self):
        self.run_cases("TP-08")

    def test_tp09_p10_p11(self):
        cases = self.run_cases("TP-09")
        self.assertEqual(set(rule for item in cases for rule in item["fails"]),
                         set(["P10", "P11"]))

    def test_tp10_scope(self):
        for case in [item for item in DEFECTS["ok_cases"] if item["tp"] == "TP-10"]:
            with self.subTest(case=case["id"]):
                work = self.make_work()
                apply_ops(work, case["ops"])
                code, data = self.check(work)
                self.assertEqual(data["failures"], [], case["id"])
                self.assertEqual(code, 0)
                self.assertEqual(data["agents_checked"], AGENT_COUNT)
        managed = json.loads(read_bytes(os.path.join(FIXTURES, "templates",
                                                     "managed-settings.windows.json"))
                             .decode("ascii"))
        self.assertNotIn("requiredMinimumVersion", managed)

    def test_tp11_no_vacuous_pass(self):
        root = self.scratch()
        empty = self.scratch()
        for argv in (["--root", root], ["--root", root, "--sources", empty]):
            code, out, _ = run_main(argv + ["--json"])
            data = json.loads(out)
            self.assertEqual(code, 1, argv)
            self.assertEqual(data["agents_checked"], 0)
            self.assertFalse(data["passed"])
            self.assertTrue(any("no declared source examined" in item["actual"]
                                for item in data["failures"]), data)
        missing = os.path.join(empty, "not-there")
        code, out, _ = run_main(["--root", root, "--sources", missing, "--json"])
        self.assertEqual((code, json.loads(out)["agents_checked"]), (1, 0))

    def test_tp11_committed_fixture_set_passes(self):
        code, out, _ = run_main(stored_args() + ["--json"])
        data = json.loads(out)
        self.assertEqual(data["failures"], [])
        self.assertEqual(code, 0)
        self.assertGreater(data["agents_checked"], 0)
        self.assertEqual(data["agents_checked"],
                         len([n for n in os.listdir(SOURCES) if n.endswith(".md")]))

    def test_tp11_ci_run_as_a_process(self):
        process = subprocess.run([sys.executable, "-B", CLI] + stored_args(),
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(process.returncode, 0, process.stdout.decode("ascii", "replace"))
        text = process.stdout.decode("ascii")
        self.assertIn("[PARITY] PASS", text)
        self.assertIn("agents_checked=%d" % AGENT_COUNT, text)
        process = subprocess.run([sys.executable, "-B", CLI, "--root", self.scratch(), "--json"],
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(process.returncode, 1)
        self.assertEqual(json.loads(process.stdout.decode("ascii"))["agents_checked"], 0)


class ContractTests(ParityCase):
    """Properties of the tool and of the fixture set beyond the TP ids."""

    def test_ok_cases_pass(self):
        for case in DEFECTS["ok_cases"]:
            with self.subTest(case=case["id"]):
                work = self.make_work()
                apply_ops(work, case["ops"])
                code, data = self.check(work)
                self.assertEqual(data["failures"], [])
                self.assertEqual(code, 0)

    def test_every_rule_has_a_defect_case(self):
        covered = set(rule for case in DEFECTS["cases"] for rule in case["fails"])
        for number in range(1, 12):
            self.assertIn("P%d" % number, covered, "no defect case fails P%d" % number)

    def test_every_defect_case_is_tagged_and_unique(self):
        ids = [case["id"] for case in DEFECTS["cases"] + DEFECTS["ok_cases"]]
        self.assertEqual(len(ids), len(set(ids)))
        for case in DEFECTS["cases"]:
            self.assertRegex(case["tp"], r"^TP-(0[2-9])$")
            self.assertTrue(case["fails"])

    def test_tool_does_not_import_what_it_checks(self):
        with open(CLI, "rb") as handle:
            tree_ = ast.parse(handle.read())
        imported = set()
        for node in ast.walk(tree_):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".")[0])
        self.assertFalse(imported & set(["agent_compiler"]), imported)

    def test_fixture_set_has_no_discoverable_folders(self):
        for base, dirs, files in os.walk(os.path.join(REPO_ROOT, "tests", "fixtures")):
            for name in dirs:
                self.assertNotIn(name, (".claude", ".agents", ".agent", ".gemini"),
                                 os.path.join(base, name))
            for name in files:
                self.assertNotEqual(name.lower(), "hooks.json", os.path.join(base, name))

    def test_stored_tree_is_a_fresh_compile(self):
        root = self.scratch()
        process = subprocess.run(
            [sys.executable, "-B", COMPILER, "--sources", SOURCES, "--all", "--root", root,
             "--skills-dir", SKILLS], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(process.returncode, 0, process.stdout.decode("ascii", "replace"))
        inverse = dict((dot, name) for name, dot in STORED_NAMES.items())
        fresh = {}
        for rel, data in tree(root).items():
            head, _, rest = rel.partition("/")
            fresh["%s/%s" % (inverse.get(head, head), rest)] = data
        stored = tree(COMPILED)
        self.assertEqual(sorted(fresh), sorted(stored))
        for rel in fresh:
            self.assertEqual(fresh[rel].replace(b"\r\n", b"\n"),
                             stored[rel].replace(b"\r\n", b"\n"), rel)

    def test_rules_not_run_are_warned_with_allow_skip_and_fail_without(self):
        work = self.make_work()
        code, data = self.check(work, templates=False)
        self.assertEqual(code, 0)
        self.assertEqual(data["warnings"], ["P10 not run: no --templates declared",
                                            "P11 not run: no --profile declared"])
        code, data = self.check(work, templates=False, allow_skip=False)
        self.assertEqual(code, 1)
        self.assertEqual(sorted(item["rule"] for item in data["failures"]), ["P10", "P11"])
        self.assertEqual(data["warnings"], [])

    def test_output_is_ascii_and_stable(self):
        work = self.make_work()
        apply_ops(work, [item for item in DEFECTS["cases"]
                         if item["id"] == "p4-maxturns-deleted"][0]["ops"])
        first = run_main(base_args(work) + ["--json"])
        second = run_main(base_args(work) + ["--json"])
        self.assertEqual(first, second)
        first[1].encode("ascii")
        text = run_main(base_args(work))
        text[1].encode("ascii")
        self.assertIn("[PARITY] FAIL", text[1])
        self.assertIn("P4 agent=fx-implementation harness=claude-code", text[1])
        data = json.loads(first[1])
        self.assertEqual(sorted(data), ["agents_checked", "failures", "passed", "warnings"])
        for item in data["failures"]:
            self.assertEqual(sorted(item), ["actual", "agent", "expected", "field", "harness",
                                            "rule"])

    def test_usage_errors_exit_2(self):
        for argv in (["--root", "x", "--stored-root", "y"], ["--profile", "bogus=file"],
                     ["--profile", "claude-code"], ["--no-such-option"]):
            code, _, _ = run_main(argv)
            self.assertEqual(code, 2, argv)
        process = subprocess.run([sys.executable, "-B", CLI, "--help"], stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE)
        self.assertEqual(process.returncode, 0)
        self.assertIn("--stored-root", process.stdout.decode("ascii"))

    def test_declared_sources_only_and_duplicates(self):
        work = self.make_work()
        one = os.path.join(work, "sources", "fx-audit.md")
        code, out, _ = run_main(["--agent", one, "--skills-dir", os.path.join(work, "skills"),
                                 "--root", os.path.join(work, "root"), "--allow-skip",
                                 "--json"])
        data = json.loads(out)
        self.assertEqual(data["agents_checked"], 1)
        self.assertEqual([item for item in data["failures"] if item["agent"] == "fx-audit"], [])
        stale = [item for item in data["failures"] if item["rule"] == "P2"]
        self.assertTrue(stale, "the report lists agents that this run does not declare")
        other = self.scratch()
        shutil.copy2(one, os.path.join(other, "fx-audit.md"))
        code, out, _ = run_main(["--agent", one, "--sources", other, "--root",
                                 os.path.join(work, "root"), "--allow-skip", "--json"])
        self.assertEqual(json.loads(out)["agents_checked"], 1)

    def test_unreadable_source_and_bad_tables_are_input_failures(self):
        work = self.make_work()
        path = os.path.join(work, "sources", "fx-audit.md")
        text = read_bytes(path).decode("ascii").replace('role: "audit"', 'role: audit')
        write_bytes(path, text.encode("ascii"))
        code, data = self.check(work)
        self.assertEqual(code, 1)
        self.assertTrue(any(item["rule"] == "INPUT" and item["agent"] == "fx-audit"
                            for item in data["failures"]), self.describe(data))
        self.assertEqual(data["agents_checked"], AGENT_COUNT - 1)
        tables = self.scratch()
        code, data = self.check(self.make_work(), extra=["--tables", tables])
        self.assertEqual(code, 1)
        self.assertTrue(any(item["field"] == "tables" for item in data["failures"]))

    def test_compiler_line_that_cannot_run_fails_the_check(self):
        """A second line that did not run is a failure, never a pass."""
        work = self.make_work()
        with mock.patch.object(hpc, "COMPILER", os.path.join(work, "no-such-compiler.py")):
            code, data = self.check(work)
        self.assertEqual(code, 1)
        self.assertTrue(any(item["rule"] == "P2" and item["field"] == "agent_compiler.py --check"
                            for item in data["failures"]), self.describe(data))

    def test_mcp_name_helpers(self):
        tables = hpc.load_tables(hpc.DEFAULT_TABLES)
        self.assertEqual(hpc.mcp_class(tables, "claude-code", "mcp__srv__write"),
                         "mcp:srv:write")
        self.assertIsNone(hpc.mcp_class(tables, "claude-code", "Read"))
        self.assertIsNone(hpc.mcp_class(tables, "antigravity", "mcp__srv__write"))
        self.assertEqual(hpc.native_set(tables, "claude-code", ["read", "mcp:srv:write"]),
                         ["Read", "mcp__srv__write"])
        self.assertEqual(hpc.native_set(tables, "antigravity", ["mcp:srv:write"]), [])
        reverse = hpc.reverse_map(tables, "claude-code", ["mcp:srv:write"])
        self.assertEqual(reverse["mcp__srv__write"], "mcp:srv:write")
        self.assertEqual(reverse["Grep"], "search")
        self.assertNotIn("PowerShell", reverse)
        self.assertIn("PowerShell", hpc.forbidden_names(tables, "claude-code"))

    def test_shared_body_walk_ignores_only_blocks_and_sees_other_edits(self):
        segments = hpc.split_sections("a\n<!-- only:claude -->\nC\n<!-- /only -->\nb\n")
        claude = hpc.render_body(segments, "claude-code")
        antigravity = hpc.render_body(segments, "antigravity")
        self.assertEqual(claude, "a\nC\nb\n")
        self.assertEqual(antigravity, "a\nb\n")
        self.assertEqual(hpc.shared_lines(claude, segments, "claude-code"),
                         hpc.shared_lines(antigravity, segments, "antigravity"))
        self.assertNotEqual(hpc.shared_lines("a\nC\nB\n", segments, "claude-code"),
                            hpc.shared_lines(antigravity, segments, "antigravity"))

    def test_absent_class_is_dropped_and_declared_in_the_report(self):
        report = json.loads(read_bytes(os.path.join(COMPILED, "scripts", "harness",
                                                    "compile-report.json")).decode("ascii"))
        entry = [item for item in report["agents"] if item["name"] == "fx-scout"][0]
        self.assertIn(("W-TOOL-ABSENT", "antigravity", "tools.search"),
                      [(w["code"], w["harness"], w["field"]) for w in entry["warnings"]])
        claude = hpc.read_output(os.path.join(COMPILED, "claude", "agents", "fx-scout.md"))
        antigravity = hpc.read_output(os.path.join(COMPILED, "agents", "agents",
                                                   "fx-scout.md"))
        self.assertEqual(claude.fm["tools"], ["Read", "Grep", "Glob"])
        self.assertEqual(antigravity.fm["tools"], ["view_file"])
        tables = hpc.load_tables(hpc.DEFAULT_TABLES)
        self.assertTrue(hpc.is_absent(tables, "antigravity", "search"))
        self.assertFalse(hpc.is_absent(tables, "claude-code", "search"))

    def test_binding_ok_accepts_unavailable_keys_and_rules_only(self):
        paths = set(["permissions.deny", "toolPermission"])
        rules = set(["write_file(context)"])
        for cell in ("permissions.deny in the managed file", "UNAVAILABLE",
                     "UNAVAILABLE in the templates (carried elsewhere)",
                     "write_file(context) refuses it", "`toolPermission`"):
            self.assertTrue(hpc.binding_ok(cell, paths, rules), cell)
        for cell in ("TODO", "?", "", "permissions.blocklist", "unavailable",
                     "toolPermissions", "permissions"):
            self.assertFalse(hpc.binding_ok(cell, paths, rules), cell)

    def test_skill_folder_listing_skips_what_the_compiler_skips(self):
        folder = self.scratch()
        for rel in ("SKILL.md", "a/b.md", "__pycache__/x.pyc", "c.pyc", ".DS_Store",
                    ".git/config"):
            write_bytes(os.path.join(folder, *rel.split("/")), b"x\n")
        self.assertEqual(sorted(hpc.list_skill_folder(folder)), ["SKILL.md", "a/b.md"])

    def p7_failures(self, work):
        code, data = self.check(work)
        return code, [item for item in data["failures"] if item["rule"] == "P7"]

    def test_p7_accepts_registered_copies_rewritten_to_crlf(self):
        work = self.make_work()
        for harness in (".claude", ".agents"):
            for rel in ("SKILL.md", "references/notes.md"):
                apply_ops(work, [{"op": "crlf", "path": "root/%s/skills/fx-skill/%s"
                                  % (harness, rel)}])
        code, failures = self.p7_failures(work)
        self.assertEqual(failures, [])

    def test_p7_accepts_a_report_that_holds_the_raw_hash(self):
        work = self.make_work()
        rel = "root/.claude/skills/fx-skill/references/notes.md"
        apply_ops(work, [{"op": "crlf", "path": rel}])
        raw = hashlib.sha256(read_bytes(os.path.join(work, *rel.split("/")))).hexdigest()
        report = os.path.join(work, "root", "scripts", "harness", "compile-report.json")
        doc = json.loads(read_bytes(report).decode("ascii"))
        doc["skills"]["fx-skill"]["claude-code"]["references/notes.md"] = raw
        write_bytes(report, json.dumps(doc, indent=2, sort_keys=True).encode("ascii"))
        _, failures = self.p7_failures(work)
        self.assertEqual(failures, [])

    def test_p7_still_fails_a_real_content_edit_even_with_crlf(self):
        work = self.make_work()
        rel = "root/.claude/skills/fx-skill/references/notes.md"
        path = os.path.join(work, *rel.split("/"))
        write_bytes(path, read_bytes(path).rstrip(b"\n") + b"\r\nextra line\r\n")
        code, failures = self.p7_failures(work)
        self.assertEqual(code, 1)
        self.assertTrue(any(item["field"].endswith("references/notes.md")
                            for item in failures), failures)

    def test_skill_hash_follows_the_compiler_line_ending_rule(self):
        folder = self.scratch()
        write_bytes(os.path.join(folder, "SKILL.md"), b"a\r\nb\r\n")
        write_bytes(os.path.join(folder, "bin.dat"), b"\x00a\r\nb\r\n")
        forms = {}
        found = hpc.list_skill_folder(folder, forms)
        sha = lambda data: hashlib.sha256(data).hexdigest()  # noqa: E731
        self.assertEqual(found["SKILL.md"], sha(b"a\nb\n"))
        self.assertEqual(found["bin.dat"], sha(b"\x00a\r\nb\r\n"))
        self.assertEqual(forms["SKILL.md"], set([sha(b"a\nb\n"), sha(b"a\r\nb\r\n")]))
        self.assertEqual(forms["bin.dat"], set([sha(b"\x00a\r\nb\r\n")]))

    def test_every_python_subprocess_of_this_suite_skips_bytecode(self):
        with open(os.path.abspath(__file__), "rb") as handle:
            tree_ = ast.parse(handle.read())
        calls = 0
        for node in ast.walk(tree_):
            if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                    and node.func.attr == "run" and node.args
                    and isinstance(node.args[0], (ast.List, ast.BinOp))):
                head = node.args[0]
                while isinstance(head, ast.BinOp):
                    head = head.left
                if not isinstance(head, ast.List) or not head.elts:
                    continue
                calls += 1
                texts = [e.value for e in head.elts if isinstance(e, ast.Constant)]
                self.assertIn("-B", texts, ast.dump(head)[:80])
        self.assertGreaterEqual(calls, 4)

    def test_stored_root_leaves_no_trace(self):
        before = self.hub_state()
        before_tmp = sorted(name for name in os.listdir(tempfile.gettempdir())
                            if name.startswith("harness-parity-"))
        code, _, _ = run_main(stored_args() + ["--json"])
        self.assertEqual(code, 0)
        after_tmp = sorted(name for name in os.listdir(tempfile.gettempdir())
                           if name.startswith("harness-parity-"))
        self.assertEqual(before_tmp, after_tmp)
        self.assertEqual(before, self.hub_state())
        self.assertFalse(os.path.exists(os.path.join(COMPILED, ".claude")))


if __name__ == "__main__":
    unittest.main()
