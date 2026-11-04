#!/usr/bin/env python3
"""Tests for scripts/agent_compiler.py version 2 (plan tasks t-2-2-2 and t-2-2-5).

Test ids follow design-toolchain.md section 2.7:

    TA-01 golden files: one fixture source per role compiles to the expected pair
    TA-02 determinism, and --check clean after a compile and failing after a byte edit
    TA-03 every E-code has a failing fixture with an assertion on code and path
    TA-04 W-COLLAPSE, W-RESIDUAL and W-HARNESS-ONLY appear in the report
    TA-05 a CRLF source compiles to LF output; a non-ASCII source is E-ENCODING
    TA-06 a legacy file compiles with W-LEGACY-LIST; --migrate prints the subset form
    TA-07 all-or-nothing: an error in one target leaves no output for that agent
    TA-08 every emitted frontmatter value is one JSON value; "off" is quoted
    TA-09 reader fuzz: constructs outside the subset are rejected, none partially read
    TA-10 the retired flag fails with E-RETIRED-FLAG
    TA-11 launch lines of unattended agents
    TA-12 declared sources only: the hand-written agents are never read or overwritten

Every compile runs with --root set to a scratch folder, never the repository. The
golden files live in tests/fixtures/compiler/golden/ and were reviewed by hand after
the compiler produced them. Python 3.8+ standard library only.
"""

import contextlib
import copy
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

import agent_compiler as ac  # noqa: E402
import schema_lite  # noqa: E402

FIXTURES = os.path.join(REPO_ROOT, "tests", "fixtures", "compiler")
SOURCES = os.path.join(FIXTURES, "sources")
SKILLS = os.path.join(FIXTURES, "skills")
GOLDEN_SOURCE = os.path.join(FIXTURES, "golden")
GOLDEN = None  # set by setUpModule: the golden tree with its dot folder names restored
TABLES = ac.DEFAULT_TABLES
CLI = os.path.join(SCRIPTS_DIR, "agent_compiler.py")
HUB_AGENTS = os.path.join(REPO_ROOT, ".claude", "agents")
CATALOG = os.path.join(REPO_ROOT, ".gemini", "compiled_subagents.json")
DROP = object()
FIELD_ORDER = ("name", "description", "role", "session_types", "tools", "model_tier",
               "limits", "skills", "isolation", "domain", "extras")
REPORT_REL = ("scripts", "harness", "compile-report.json")


def run(*argv):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = ac.main(list(argv))
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


def source_text(body="# t-agent\n\nDo the work.\n", **fields):
    values = {"name": "t-agent", "description": "A test agent. Spawn it in tests.",
              "role": "implementation", "session_types": ["supervised"],
              "tools": ["read", "write"], "model_tier": "standard",
              "limits": {"max_turns": 10}, "domain": "engineering"}
    for key, value in fields.items():
        if value is DROP:
            values.pop(key, None)
        else:
            values[key] = value
    lines = ["---"]
    for key in FIELD_ORDER:
        if key in values:
            lines.append("%s: %s" % (key, json.dumps(values[key], sort_keys=True)))
    lines.append("---")
    return "\n".join(lines) + "\n" + body


def write_bytes(path, data):
    directory = os.path.dirname(path)
    if directory and not os.path.isdir(directory):
        os.makedirs(directory)
    with open(path, "wb") as handle:
        handle.write(data)


def read_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def normalized(path):
    return read_bytes(path).replace(b"\r\n", b"\n")


def tree(root):
    found = []
    for base, _, files in os.walk(root):
        for name in files:
            found.append(os.path.relpath(os.path.join(base, name), root).replace(os.sep, "/"))
    return sorted(found)


def digest_tree(root):
    return dict((rel, hashlib.sha256(read_bytes(os.path.join(root, *rel.split("/")))).hexdigest())
                for rel in tree(root)) if os.path.isdir(root) else None


def load_json(path):
    return json.loads(read_bytes(path).decode("ascii"))


GOLDEN_FOLDERS = (("claude", ".claude"), ("agents", ".agents"), ("scripts", "scripts"))
_GOLDEN_TEMP = []


def setUpModule():
    """Materialize the golden tree in a scratch root.

    The folders rest as claude/ and agents/ in the repository, so that no harness can
    discover them (CC-08); here they get their dot names back to be compared.
    """
    global GOLDEN
    root = tempfile.mkdtemp(prefix="agent-compiler-golden-")
    _GOLDEN_TEMP.append(root)
    for stored, real in GOLDEN_FOLDERS:
        shutil.copytree(os.path.join(GOLDEN_SOURCE, stored), os.path.join(root, real))
    GOLDEN = root


def tearDownModule():
    for root in _GOLDEN_TEMP:
        shutil.rmtree(root, True)


class CompilerCase(unittest.TestCase):
    """Base class: scratch folders, helpers, and a guard on the real discovery folders."""

    @classmethod
    def setUpClass(cls):
        cls.hub_before = cls.hub_state()

    @classmethod
    def tearDownClass(cls):
        assert cls.hub_state() == cls.hub_before, "a test touched the hub discovery folders"

    @staticmethod
    def hub_state():
        catalog = hashlib.sha256(read_bytes(CATALOG)).hexdigest() \
            if os.path.isfile(CATALOG) else None
        return (digest_tree(HUB_AGENTS), os.path.exists(os.path.join(REPO_ROOT, ".agents")),
                os.path.exists(os.path.join(REPO_ROOT, ".claude", "skills")), catalog)

    def scratch(self):
        path = tempfile.mkdtemp(prefix="agent-compiler-test-")
        self.addCleanup(shutil.rmtree, path, True)
        return path

    def compile(self, sources, root, *extra):
        code, out, err = run("--sources", sources, "--all", "--root", root, "--json", *extra)
        result = json.loads(out) if out.strip().startswith("{") else None
        return code, result, err

    def single(self, text, name="t-agent", *extra, **kw):
        """Compile one source text into scratch folders; return (code, result, root)."""
        base = self.scratch()
        sources = os.path.join(base, "src")
        root = os.path.join(base, "out")
        write_bytes(os.path.join(sources, name + ".md"),
                    text if isinstance(text, bytes) else text.encode("ascii"))
        code, result, _ = self.compile(sources, root, *extra)
        return code, result, root

    def fixtures(self, root, *extra):
        return self.compile(SOURCES, root, "--skills-dir", SKILLS, *extra)

    def has_error(self, result, code, path=None, harness=None):
        for item in result["errors"]:
            if (item["code"] == code and (path is None or item["path"] == path)
                    and (harness is None or item.get("harness") == harness)):
                return True
        return False

    def assertError(self, result, code, path=None, harness=None):
        self.assertTrue(self.has_error(result, code, path, harness),
                        "expected %s at %s, got %r" % (code, path, result["errors"]))

    def tables_copy(self, edit):
        directory = os.path.join(self.scratch(), "tables")
        os.makedirs(directory)
        for name, filename in ac.TABLE_FILES:
            doc = load_json(os.path.join(TABLES, filename))
            edit(name, doc)
            with open(os.path.join(directory, filename), "w", newline="\n") as handle:
                json.dump(doc, handle, indent=2)
        return directory

    def report(self, root):
        return load_json(os.path.join(root, *REPORT_REL))

    def entry(self, root, name):
        for item in self.report(root)["agents"]:
            if item["name"] == name:
                return item
        self.fail("no report entry for %s" % name)


# --- TA-01 -----------------------------------------------------------------------

class TestGolden(CompilerCase):

    def test_ta01_fixture_set_compiles_to_the_golden_tree(self):
        root = self.scratch()
        code, result, _ = self.fixtures(root)
        self.assertEqual(code, 0, result)
        self.assertEqual(tree(root), tree(GOLDEN))
        for rel in tree(GOLDEN):
            self.assertEqual(normalized(os.path.join(root, *rel.split("/"))),
                             normalized(os.path.join(GOLDEN, *rel.split("/"))), rel)

    def test_ta01_one_fixture_per_role(self):
        roles = sorted(item["role"] for item in self.report(GOLDEN)["agents"])
        self.assertEqual(roles, sorted(ac.ROLES))

    def test_ta01_report_entries_match_the_outputs(self):
        report = self.report(GOLDEN)
        self.assertEqual(schema_lite.validate(report, ac.load_schema(ac.REPORT_SCHEMA_FILE)), [])
        self.assertEqual(report["schema"], "compile-report/1")
        self.assertEqual(report["compiler"], "agent_compiler.py/2")
        self.assertEqual([item["name"] for item in report["agents"]],
                         sorted(item["name"] for item in report["agents"]))
        for item in report["agents"]:
            self.assertEqual(sorted(item["outputs"]), ["antigravity", "claude-code"])
            for harness, output in item["outputs"].items():
                data = read_bytes(os.path.join(GOLDEN, *output["path"].split("/")))
                self.assertEqual(hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest(),
                                 output["sha256"])

    def test_ta01_nine_field_dispositions_of_the_orchestrator(self):
        fields = self.entry(GOLDEN, "fx-orchestrator")["fields"]
        self.assertEqual(fields["session_types.unattended"],
                         {"claude-code": "launch-line", "antigravity": "not-offered:D-24"})
        self.assertEqual(fields["limits.max_turns"],
                         {"claude-code": "mapped:maxTurns", "antigravity": "recorded:human-gate"})
        self.assertEqual(fields["limits.budget.usd"],
                         {"claude-code": "launch-line", "antigravity": "recorded:human-gate"})
        self.assertEqual(fields["isolation"],
                         {"claude-code": "mapped:isolation", "antigravity": "recorded:human-gate"})
        self.assertEqual(fields["model_tier"],
                         {"claude-code": "mapped:model", "antigravity": "collapsed:pro"})
        self.assertEqual(fields["role"],
                         {"claude-code": "recorded:report",
                          "antigravity": "mapped:commandExecutionPolicy"})
        self.assertEqual(fields["domain"],
                         {"claude-code": "recorded:report", "antigravity": "recorded:report"})

    def test_ta01_every_source_field_has_a_disposition_on_both_harnesses(self):
        for item in self.report(GOLDEN)["agents"]:
            for harness in ac.HARNESSES:
                for key in ("name", "description", "body", "role", "tools", "model_tier",
                            "limits.max_turns", "isolation", "domain"):
                    self.assertIn(harness, item["fields"][key], (item["name"], key))

    def test_ta01_harness_blocks_differ_only_inside_the_blocks(self):
        claude = normalized(os.path.join(GOLDEN, ".claude", "agents", "fx-implementation.md"))
        agy = normalized(os.path.join(GOLDEN, ".agents", "agents", "fx-implementation.md"))
        self.assertIn(b"Claude Code note", claude)
        self.assertNotIn(b"Antigravity note", claude)
        self.assertIn(b"Antigravity note", agy)
        self.assertNotIn(b"Claude Code note", agy)
        self.assertNotIn(b"only:", claude + agy)
        self.assertEqual(self.entry(GOLDEN, "fx-implementation")["harness_sections"],
                         [{"harness": "claude-code", "lines": 1},
                          {"harness": "antigravity", "lines": 1}])

    def test_ta01_provenance_comment_is_the_first_body_line(self):
        for rel in tree(GOLDEN):
            if rel.endswith("/fx-audit.md"):
                text = normalized(os.path.join(GOLDEN, *rel.split("/"))).decode("ascii")
                lines = text.split("\n")
                end = lines.index("---", 1)
                self.assertTrue(lines[end + 1].startswith(ac.PROVENANCE_PREFIX), rel)
                self.assertTrue(lines[end + 1].endswith("; do not edit -->"), rel)

    def test_ta01_read_only_roles_disallow_the_write_capable_tools(self):
        text = normalized(os.path.join(GOLDEN, ".claude", "agents", "fx-audit.md")).decode("ascii")
        self.assertIn('disallowedTools: ["Agent", "Bash", "Edit", "NotebookEdit", '
                      '"PowerShell", "Write"]', text)
        agy = normalized(os.path.join(GOLDEN, ".agents", "agents", "fx-audit.md")).decode("ascii")
        self.assertIn('tools: ["view_file"]', agy)
        self.assertIn('commandExecutionPolicy: "off"', agy)

    def test_the_shipped_tables_load_and_carry_evidence(self):
        tables = ac.load_tables(TABLES)
        for harness in ac.HARNESSES:
            for cls in ac.CLASSES:
                entry = tables["tool-names"]["harnesses"][harness][cls]
                self.assertTrue(entry["evidence"].strip(), (harness, cls))
        agy = tables["tool-names"]["harnesses"]["antigravity"]
        self.assertEqual(sorted(cls for cls in ac.CLASSES if agy[cls]["names"]),
                         ["agent_spawn", "ask_user", "edit", "read", "shell", "web_read",
                          "write"])
        self.assertEqual(sorted(cls for cls in ac.CLASSES if agy[cls].get("absent")),
                         ["internal", "search", "web_write"])
        for cls in ac.CLASSES:
            self.assertTrue(agy[cls]["names"] or agy[cls].get("absent"), cls)
        for cls in ("search", "edit", "web_read", "web_write", "ask_user", "internal"):
            self.assertIn("S-L19", agy[cls]["evidence"], cls)
            self.assertIn("app's list was not read and may differ", agy[cls]["evidence"], cls)
        claude = tables["tool-names"]["harnesses"]["claude-code"]
        self.assertEqual(sorted(cls for cls in ac.CLASSES if claude[cls].get("absent")),
                         ["web_write"])


# --- TA-02 -----------------------------------------------------------------------

class TestDeterminismAndCheck(CompilerCase):

    def test_ta02_two_runs_are_byte_identical(self):
        first, second = self.scratch(), self.scratch()
        self.assertEqual(self.fixtures(first)[0], 0)
        self.assertEqual(self.fixtures(second)[0], 0)
        self.assertEqual(digest_tree(first), digest_tree(second))

    def test_ta02_a_second_run_changes_nothing(self):
        root = self.scratch()
        self.fixtures(root)
        before = digest_tree(root)
        code, result, _ = self.fixtures(root)
        self.assertEqual(code, 0)
        self.assertEqual(digest_tree(root), before)
        self.assertEqual(set(item["status"] for item in result["agents"]), set(["unchanged"]))

    def test_ta02_check_is_clean_after_a_compile(self):
        root = self.scratch()
        self.fixtures(root)
        before = digest_tree(root)
        code, result, _ = self.fixtures(root, "--check")
        self.assertEqual(code, 0, result)
        self.assertEqual(result["drift"], [])
        self.assertEqual(digest_tree(root), before)

    def test_ta02_check_reports_drift_after_a_one_byte_edit_of_each_artifact(self):
        root = self.scratch()
        self.fixtures(root)
        artifacts = [".claude/agents/fx-audit.md", ".agents/agents/fx-audit.md",
                     "scripts/harness/compile-report.json",
                     ".claude/skills/fx-skill/SKILL.md",
                     ".agents/skills/fx-skill/references/notes.md"]
        for rel in artifacts:
            path = os.path.join(root, *rel.split("/"))
            original = read_bytes(path)
            edited = bytearray(original)
            index = len(edited) - 3
            edited[index] = ord("#") if edited[index] != ord("#") else ord("%")
            write_bytes(path, bytes(edited))
            code, result, _ = self.fixtures(root, "--check")
            self.assertEqual(code, 1, rel)
            self.assertIn(rel, [item["path"] for item in result["drift"]], rel)
            self.assertEqual(result["errors"], [], rel)
            write_bytes(path, original)
            self.assertEqual(self.fixtures(root, "--check")[0], 0, rel)

    def test_ta02_a_one_byte_edit_inside_the_provenance_hash_is_drift(self):
        root = self.scratch()
        self.fixtures(root)
        path = os.path.join(root, ".agents", "agents", "fx-audit.md")
        original = read_bytes(path)
        index = original.index(b"sha256:") + len(b"sha256:") + 3
        edited = bytearray(original)
        edited[index] = ord("0") if edited[index] != ord("0") else ord("1")
        write_bytes(path, bytes(edited))
        code, result, _ = self.fixtures(root, "--check")
        self.assertEqual(code, 1)
        self.assertIn(".agents/agents/fx-audit.md", [item["path"] for item in result["drift"]])

    def test_ta02_a_damaged_provenance_prefix_reads_as_a_foreign_file(self):
        root = self.scratch()
        self.fixtures(root)
        path = os.path.join(root, ".claude", "agents", "fx-audit.md")
        write_bytes(path, read_bytes(path).replace(b"generated by", b"Generated by"))
        code, result, _ = self.fixtures(root, "--check")
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/agents/fx-audit.md")

    def test_ta02_check_reports_a_missing_output(self):
        root = self.scratch()
        self.fixtures(root)
        os.remove(os.path.join(root, ".agents", "agents", "fx-discovery.md"))
        code, result, _ = self.fixtures(root, "--check")
        self.assertEqual(code, 1)
        self.assertEqual([item["state"] for item in result["drift"]
                          if item["path"] == ".agents/agents/fx-discovery.md"], ["missing"])

    def test_ta02_check_writes_nothing(self):
        root = self.scratch()
        code, result, _ = self.fixtures(root, "--check")
        self.assertEqual(code, 1)
        self.assertEqual(tree(root), [])

    def test_ta02_check_reads_crlf_as_clean(self):
        root = self.scratch()
        self.fixtures(root)
        path = os.path.join(root, ".claude", "agents", "fx-audit.md")
        write_bytes(path, read_bytes(path).replace(b"\n", b"\r\n"))
        self.assertEqual(self.fixtures(root, "--check")[0], 0)

    def test_dry_run_writes_nothing_and_reports_pending_writes(self):
        root = self.scratch()
        code, result, _ = self.fixtures(root, "--dry-run")
        self.assertEqual(code, 0)
        self.assertEqual(tree(root), [])
        self.assertEqual(set(item["status"] for item in result["agents"]),
                         set(["would-write"]))
        self.assertTrue(result["pending"])
        self.assertEqual(result["drift"], [])


# --- TA-03 -----------------------------------------------------------------------

class TestErrorCatalog(CompilerCase):

    def test_ta03_e_src_parse_block_list(self):
        text = ('---\nname: "t-agent"\ndescription: "x"\ntools:\n  - read\n---\n# t-agent\n')
        code, result, root = self.single(text)
        self.assertEqual(code, 1)
        self.assertError(result, "E-SRC-PARSE", "line 4")
        self.assertEqual(tree(root), [])

    def test_ta03_e_src_parse_missing_fence(self):
        code, result, _ = self.single('name: "t-agent"\n')
        self.assertError(result, "E-SRC-PARSE", "line 1")

    def test_ta03_e_src_parse_bad_only_marker(self):
        code, result, _ = self.single(source_text(body="# t\n<!-- only:claude -->\ntext\n"))
        self.assertEqual(code, 1)
        self.assertError(result, "E-SRC-PARSE")

    def test_ta03_e_src_schema_bad_role(self):
        code, result, root = self.single(source_text(role="wizard"))
        self.assertEqual(code, 1)
        self.assertError(result, "E-SRC-SCHEMA", "$.role")
        self.assertEqual(tree(root), [])

    def test_ta03_e_src_schema_missing_required_field(self):
        code, result, _ = self.single(source_text(domain=DROP))
        self.assertTrue(any(item["code"] == "E-SRC-SCHEMA" and
                            "domain" in item["path"] + item["message"]
                            for item in result["errors"]), result["errors"])

    def test_ta03_e_src_schema_name_must_equal_the_file_stem(self):
        code, result, _ = self.single(source_text(name="other-name"), name="t-agent")
        self.assertError(result, "E-SRC-SCHEMA", "$.name")

    def test_ta03_e_encoding_raw_byte_and_json_escape(self):
        raw = source_text(body="# t-agent\n\nCaf").encode("ascii") + bytes((0xC3, 0xA9)) + b"\n"
        code, result, root = self.single(raw)
        self.assertEqual(code, 1)
        self.assertError(result, "E-ENCODING", "line 13")
        self.assertEqual(tree(root), [])
        escaped = source_text().replace('"A test agent. Spawn it in tests."',
                                        '"caf\\u00e9 agent"')
        code, result, _ = self.single(escaped)
        self.assertError(result, "E-ENCODING", "$.description")

    def test_ta03_e_name_collision_across_two_folders(self):
        base = self.scratch()
        for folder in ("a", "b"):
            write_bytes(os.path.join(base, folder, "t-agent.md"), source_text().encode("ascii"))
        root = os.path.join(base, "out")
        code, out, _ = run("--sources", os.path.join(base, "a"), "--sources",
                           os.path.join(base, "b"), "--all", "--root", root, "--json")
        result = json.loads(out)
        self.assertEqual(code, 1)
        collisions = [item for item in result["errors"] if item["code"] == "E-NAME-COLLISION"]
        self.assertEqual(len(collisions), 2)
        self.assertEqual(set(item["path"] for item in collisions), set(["$.name"]))
        self.assertEqual(tree(root), [])

    def test_ta03_e_role_tools(self):
        code, result, root = self.single(source_text(role="audit", tools=["read", "shell"]))
        self.assertError(result, "E-ROLE-TOOLS", "$.tools[1]")
        self.assertEqual(tree(root), [])
        for cls in ("edit", "write", "web_write", "agent_spawn"):
            code, result, _ = self.single(source_text(role="discovery", tools=["read", cls]))
            self.assertError(result, "E-ROLE-TOOLS", "$.tools[1]")

    def test_ta03_e_role_tools_for_an_mcp_tool_not_declared_read_only(self):
        code, result, _ = self.single(source_text(role="audit", tools=["read", "mcp:s:t"]))
        self.assertError(result, "E-ROLE-TOOLS", "$.tools[1]")

        def declare(name, doc):
            if name == "tool-names":
                doc["mcp_read_only"] = ["mcp:s:t"]
        tables = self.tables_copy(declare)
        code, result, _ = self.single(source_text(role="audit", tools=["read", "mcp:s:t"]),
                                      "t-agent", "--tables", tables, "--target", "claude")
        self.assertEqual(code, 0, result)

    def test_ta03_e_role_session(self):
        code, result, _ = self.single(source_text(
            role="gate_keeper", session_types=["unattended"],
            limits={"max_turns": 5, "budget": {"usd": 1}}))
        self.assertError(result, "E-ROLE-SESSION", "$.session_types[0]")

    def test_ta03_e_isolation(self):
        text = source_text(session_types=["supervised", "unattended"],
                           limits={"max_turns": 5, "budget": {"usd": 1}})
        code, result, root = self.single(text)
        self.assertError(result, "E-ISOLATION", "$.isolation")
        self.assertEqual(tree(root), [])
        ok = source_text(session_types=["supervised", "unattended"], isolation="worktree",
                         limits={"max_turns": 5, "budget": {"usd": 1}})
        self.assertEqual(self.single(ok)[0], 0)

    def test_ta03_e_limits_missing(self):
        code, result, _ = self.single(source_text(limits=DROP))
        self.assertError(result, "E-LIMITS-MISSING", "$.limits.max_turns")
        code, result, _ = self.single(source_text(
            session_types=["unattended"], isolation="worktree", limits={"max_turns": 5}))
        self.assertError(result, "E-LIMITS-MISSING", "$.limits.budget.usd")

    def test_ta03_e_tool_unmapped(self):
        # An MCP tool has no verified Antigravity name format: refused there, never guessed.
        code, result, root = self.single(source_text(tools=["read", "mcp:srv:tool"]))
        self.assertEqual(code, 1)
        self.assertError(result, "E-TOOL-UNMAPPED", "$.tools[1]", "antigravity")
        self.assertFalse(self.has_error(result, "E-TOOL-UNMAPPED", None, "claude-code"))
        self.assertEqual(tree(root), [])
        code, result, root = self.single(source_text(tools=["read", "mcp:srv:tool"]),
                                         "t-agent", "--target", "claude")
        self.assertEqual(code, 0, result)
        self.assertEqual(tree(root), [".claude/agents/t-agent.md",
                                      "scripts/harness/compile-report.json"])
        data = read_bytes(os.path.join(root, ".claude", "agents", "t-agent.md")).decode("ascii")
        self.assertIn('"mcp__srv__tool"', data)
        # An empty entry that is not declared absent stays unmapped on Claude Code too.
        def undeclare(name, doc):
            if name == "tool-names":
                del doc["harnesses"]["claude-code"]["web_write"]["absent"]
        code, result, _ = self.single(source_text(tools=["read", "web_write"]),
                                      "t-agent", "--target", "claude",
                                      "--tables", self.tables_copy(undeclare))
        self.assertError(result, "E-TOOL-UNMAPPED", "$.tools[1]", "claude-code")

    def test_ta03_e_tier_unmapped(self):
        def drop(name, doc):
            if name == "tier-map":
                del doc["harnesses"]["claude-code"]["standard"]
        tables = self.tables_copy(drop)
        code, result, root = self.single(source_text(), "t-agent", "--tables", tables)
        self.assertError(result, "E-TIER-UNMAPPED", "$.model_tier", "claude-code")
        self.assertEqual(tree(root), [])

    def test_ta03_e_extra_undocumented(self):
        code, result, _ = self.single(source_text(extras={"claude": {"notARealClaudeKey": "plan"}}))
        self.assertError(result, "E-EXTRA-UNDOCUMENTED", "$.extras.claude.notARealClaudeKey")
        code, result, _ = self.single(source_text(extras={"antigravity": {"made_up": True}}))
        self.assertError(result, "E-EXTRA-UNDOCUMENTED", "$.extras.antigravity.made_up")
        code, result, _ = self.single(source_text(extras={"claude": {"effort": 3}}))
        self.assertError(result, "E-EXTRA-UNDOCUMENTED", "$.extras.claude.effort")
        code, result, _ = self.single(source_text(
            extras={"antigravity": {"commandExecutionPolicy": "eager"}}))
        self.assertError(result, "E-EXTRA-UNDOCUMENTED",
                         "$.extras.antigravity.commandExecutionPolicy")

    def test_permission_mode_extra_compiles_into_the_claude_frontmatter(self):
        code, result, root = self.single(source_text(extras={"claude": {"permissionMode": "dontAsk"}}))
        self.assertEqual(code, 0, result)
        data = read_bytes(os.path.join(root, ".claude", "agents", "t-agent.md")).decode("ascii")
        self.assertIn('permissionMode: "dontAsk"', data)

    def test_permission_mode_extra_rejects_a_value_outside_the_enum(self):
        code, result, _ = self.single(source_text(extras={"claude": {"permissionMode": "yolo"}}))
        self.assertError(result, "E-EXTRA-UNDOCUMENTED", "$.extras.claude.permissionMode")

    def test_permission_mode_extra_rejects_bypass_permissions_and_auto(self):
        for value in ("bypassPermissions", "auto"):
            code, result, _ = self.single(source_text(extras={"claude": {"permissionMode": value}}))
            self.assertError(result, "E-EXTRA-UNDOCUMENTED", "$.extras.claude.permissionMode")

    def test_permission_mode_extra_leaves_antigravity_unchanged_and_is_harness_only(self):
        code, result, root = self.single(source_text(extras={"claude": {"permissionMode": "dontAsk"}}))
        self.assertEqual(code, 0, result)
        code, result, base = self.single(source_text())
        self.assertEqual(code, 0, result)
        path = os.path.join(".agents", "agents", "t-agent.md")
        def body(folder):
            lines = read_bytes(os.path.join(folder, path)).decode("ascii").splitlines()
            return [line for line in lines if not line.startswith("<!-- generated by")]
        self.assertEqual(body(root), body(base))
        warnings = [(item["code"], item["harness"], item["field"])
                    for item in self.entry(root, "t-agent")["warnings"]]
        self.assertIn(("W-HARNESS-ONLY", "claude-code", "extras.claude.permissionMode"), warnings)

    def test_ta03_e_hooks_under_lock(self):
        for harness in ("claude", "antigravity"):
            code, result, root = self.single(source_text(extras={harness: {"hooks": {}}}))
            self.assertError(result, "E-HOOKS-UNDER-LOCK", "$.extras.%s.hooks" % harness)
            self.assertEqual(tree(root), [])

    def test_ta03_e_skill_missing(self):
        code, result, root = self.single(source_text(skills=["skills/nope"]))
        self.assertError(result, "E-SKILL-MISSING", "$.skills[0]")
        self.assertEqual(tree(root), [])

    def test_ta03_e_output_foreign_refuses_to_overwrite(self):
        base = self.scratch()
        sources, root = os.path.join(base, "src"), os.path.join(base, "out")
        write_bytes(os.path.join(sources, "t-agent.md"), source_text().encode("ascii"))
        foreign = os.path.join(root, ".claude", "agents", "t-agent.md")
        write_bytes(foreign, b"hand written agent\n")
        code, result, _ = self.compile(sources, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/agents/t-agent.md", "claude-code")
        self.assertEqual(read_bytes(foreign), b"hand written agent\n")
        self.assertFalse(os.path.exists(os.path.join(root, ".agents", "agents", "t-agent.md")))

    def test_ta03_e_table_invalid_aborts_the_run(self):
        def damage(name, doc):
            if name == "tool-names":
                del doc["harnesses"]["antigravity"]["read"]
        tables = self.tables_copy(damage)
        code, result, root = self.single(source_text(), "t-agent", "--tables", tables)
        self.assertEqual(code, 1)
        self.assertError(result, "E-TABLE-INVALID")
        self.assertEqual(tree(root), [])

    def test_ta03_e_table_invalid_for_an_entry_without_evidence(self):
        def blank(name, doc):
            if name == "tool-names":
                doc["harnesses"]["antigravity"]["read"]["evidence"] = ""
        tables = self.tables_copy(blank)
        code, result, _ = self.single(source_text(), "t-agent", "--tables", tables)
        self.assertError(result, "E-TABLE-INVALID")

    def test_ta03_e_table_invalid_for_a_name_on_two_classes(self):
        def clash(name, doc):
            if name == "tool-names":
                doc["harnesses"]["claude-code"]["write"]["names"].append("Read")
        tables = self.tables_copy(clash)
        code, result, _ = self.single(source_text(), "t-agent", "--tables", tables)
        self.assertError(result, "E-TABLE-INVALID")

    def test_ta03_e_table_invalid_for_a_denied_name_that_is_also_granted(self):
        def clash(name, doc):
            if name == "tool-names":
                doc["harnesses"]["claude-code"]["write"]["denied_extra"] = ["Read"]
        tables = self.tables_copy(clash)
        code, result, _ = self.single(source_text(), "t-agent", "--tables", tables)
        self.assertError(result, "E-TABLE-INVALID")

    def test_shell_grants_bash_only_and_powershell_stays_denied_to_read_only_roles(self):
        code, result, root = self.single(source_text(tools=["read", "shell"]))
        self.assertEqual(code, 0, result)
        data = read_bytes(os.path.join(root, ".claude", "agents", "t-agent.md")).decode("ascii")
        self.assertIn('tools: ["Read", "Bash"]', data)
        self.assertNotIn("PowerShell", data)
        code, result, root = self.single(source_text(role="audit", tools=["read"]))
        lines = read_bytes(os.path.join(root, ".claude", "agents", "t-agent.md")
                           ).decode("ascii").split("\n")
        tools_line = [line for line in lines if line.startswith("tools:")][0]
        denied_line = [line for line in lines if line.startswith("disallowedTools:")][0]
        self.assertNotIn("PowerShell", tools_line)
        self.assertIn('"PowerShell"', denied_line)

    def test_ta03_e_field_unaccounted_when_a_field_has_no_disposition(self):
        with self.assertRaises(ac.Problem) as caught:
            ac.verify_accounted({"mystery": 1}, {"name": {"claude-code": "mapped:name"}},
                                ("claude-code",))
        self.assertEqual(caught.exception.code, "E-FIELD-UNACCOUNTED")

    def test_ta03_errors_name_the_agent(self):
        code, result, _ = self.single(source_text(role="wizard"))
        self.assertEqual([item["agent"] for item in result["errors"]][0], "t-agent")


# --- TA-04 -----------------------------------------------------------------------

class TestWarnings(CompilerCase):

    def codes(self, entry):
        return sorted((item["code"], item["harness"], item["field"]) for item in entry["warnings"])

    def test_ta04_collapse_residual_and_harness_only_in_the_report(self):
        root = self.scratch()
        self.fixtures(root)
        implementation = self.codes(self.entry(root, "fx-implementation"))
        self.assertIn(("W-COLLAPSE", "antigravity", "model_tier"), implementation)
        self.assertIn(("W-RESIDUAL", "antigravity", "limits.max_turns"), implementation)
        self.assertIn(("W-RESIDUAL", "antigravity", "isolation"), implementation)
        self.assertIn(("W-HARNESS-ONLY", "antigravity",
                       "extras.antigravity.inheritCustomizations"), implementation)
        discovery = self.codes(self.entry(root, "fx-discovery"))
        self.assertIn(("W-HARNESS-ONLY", "claude-code", "extras.claude.effort"), discovery)
        self.assertIn(("W-RESIDUAL", "claude-code", "limits.budget.seconds"), discovery)
        self.assertIn(("W-RESIDUAL", "antigravity", "limits.budget.usd"), discovery)
        self.assertNotIn(("W-COLLAPSE", "antigravity", "model_tier"), discovery)

    def test_ta04_no_collapse_on_claude_code(self):
        root = self.scratch()
        self.fixtures(root)
        for item in self.report(root)["agents"]:
            self.assertEqual(item["fields"]["model_tier"]["claude-code"], "mapped:model")

    def test_ta04_warnings_do_not_fail_the_run_unless_strict(self):
        root = self.scratch()
        code, result, _ = self.fixtures(root)
        self.assertEqual(code, 0)
        self.assertTrue(result["warnings"])
        code, result, _ = self.fixtures(root, "--strict-warnings")
        self.assertEqual(code, 1)

    def test_ta04_w_eager_when_a_role_allows_a_looser_policy(self):
        def loosen(name, doc):
            if name == "role-rules":
                doc["roles"]["implementation"]["command_policy_allowed"].append("auto")
        tables = self.tables_copy(loosen)
        text = source_text(extras={"antigravity": {"commandExecutionPolicy": "auto"}})
        code, result, root = self.single(text, "t-agent", "--tables", tables)
        self.assertEqual(code, 0, result)
        self.assertIn(("W-EAGER", "antigravity", "extras.antigravity.commandExecutionPolicy"),
                      self.codes(self.entry(root, "t-agent")))
        agy = read_bytes(os.path.join(root, ".agents", "agents", "t-agent.md")).decode("ascii")
        self.assertIn('commandExecutionPolicy: "auto"', agy)

    def test_ta04_a_stricter_policy_than_the_role_is_allowed(self):
        text = source_text(extras={"antigravity": {"commandExecutionPolicy": "off"}})
        code, result, root = self.single(text)
        self.assertEqual(code, 0, result)
        agy = read_bytes(os.path.join(root, ".agents", "agents", "t-agent.md")).decode("ascii")
        self.assertIn('commandExecutionPolicy: "off"', agy)
        self.assertNotIn("W-EAGER", [item["code"] for item in result["warnings"]])


# --- TA-05 -----------------------------------------------------------------------

class TestEndings(CompilerCase):

    def test_ta05_crlf_source_compiles_to_lf_output(self):
        lf = source_text()
        code, result, lf_root = self.single(lf)
        code_crlf, result_crlf, crlf_root = self.single(lf.replace("\n", "\r\n").encode("ascii"))
        self.assertEqual((code, code_crlf), (0, 0))
        self.assertEqual(digest_tree(lf_root), digest_tree(crlf_root))
        for rel in tree(crlf_root):
            self.assertNotIn(b"\r", read_bytes(os.path.join(crlf_root, *rel.split("/"))), rel)

    def test_ta05_a_bare_carriage_return_is_a_parse_error(self):
        code, result, _ = self.single(source_text(body="# t\rmore\n"))
        self.assertError(result, "E-SRC-PARSE")

    def test_ta05_outputs_are_ascii_and_end_with_one_newline(self):
        root = self.scratch()
        self.fixtures(root)
        for rel in tree(root):
            data = read_bytes(os.path.join(root, *rel.split("/")))
            data.decode("ascii")
            if rel.endswith(".md") or rel.endswith(".json"):
                self.assertTrue(data.endswith(b"\n"), rel)


# --- TA-06 -----------------------------------------------------------------------

LEGACY = ("---\nname: t-agent\ndescription: A legacy agent, with bare words: and a colon\n"
          "role: implementation\nsession_types: [supervised]\ntools: [read, write]\n"
          "model_tier: standard\nlimits: {\"max_turns\": 12}\ndomain: engineering\n---\n"
          "# t-agent\n\nBody.\n")


class TestLegacy(CompilerCase):

    def test_ta06_a_legacy_file_is_refused_outside_migrate(self):
        code, result, root = self.single(LEGACY)
        self.assertEqual(code, 1)
        self.assertError(result, "E-SRC-PARSE", "line 2")
        message = [item["message"] for item in result["errors"]
                   if item["code"] == "E-SRC-PARSE"][0]
        self.assertIn("run --migrate", message)
        self.assertEqual(tree(root), [])

    def test_ta06_migrate_reads_a_legacy_file_and_warns(self):
        path = os.path.join(self.scratch(), "t-agent.md")
        write_bytes(path, LEGACY.encode("ascii"))
        code, out, _ = run("--agent", path, "--migrate", "--json")
        result = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(sorted(item["field"] for item in result["warnings"]
                                if item["code"] == "W-LEGACY-LIST"),
                         ["description", "domain", "model_tier", "name", "role",
                          "session_types", "tools"])

    def test_ta06_migrate_prints_the_subset_form(self):
        base = self.scratch()
        path = os.path.join(base, "t-agent.md")
        write_bytes(path, LEGACY.encode("ascii"))
        code, out, _ = run("--agent", path, "--migrate")
        self.assertEqual(code, 0)
        self.assertIn('name: "t-agent"', out)
        self.assertIn('tools: ["read", "write"]', out)
        self.assertIn("session_types: [\"supervised\"]", out)
        strict, _, _, hits = ac.parse_source(out, legacy=False)
        legacy, _, _, _ = ac.parse_source(LEGACY, legacy=True)
        self.assertEqual(strict, legacy)
        self.assertEqual(hits, [])
        self.assertTrue(out.endswith("Body.\n"))

    def test_ta06_a_migrated_file_compiles_without_the_warning(self):
        base = self.scratch()
        path = os.path.join(base, "t-agent.md")
        write_bytes(path, LEGACY.encode("ascii"))
        code, out, _ = run("--agent", path, "--migrate")
        code, result, _ = self.single(out)
        self.assertEqual(code, 0, result)
        self.assertEqual([item for item in result["warnings"] if item["code"] == "W-LEGACY-LIST"], [])

    def test_ta06_migrate_with_json_output(self):
        base = self.scratch()
        path = os.path.join(base, "t-agent.md")
        write_bytes(path, LEGACY.encode("ascii"))
        code, out, _ = run("--agent", path, "--migrate", "--json")
        result = json.loads(out)
        self.assertEqual(code, 0)
        self.assertEqual(len(result["migrate"]), 1)
        self.assertEqual(result["migrate"][0]["legacy_lines"], [2, 3, 4, 5, 6, 7, 9])

    def test_ta06_ambiguous_bare_scalars_stay_rejected_in_legacy_mode(self):
        path = os.path.join(self.scratch(), "t-agent.md")
        for word in ("yes", "on", "off", "~", "NULL", "True", "2026-01-01", "0755", "1.5"):
            write_bytes(path, LEGACY.replace("domain: engineering", "domain: " + word)
                        .encode("ascii"))
            code, out, _ = run("--agent", path, "--migrate", "--json")
            result = json.loads(out)
            self.assertEqual(code, 1, word)
            self.assertError(result, "E-SRC-PARSE")

    def test_ta06_migrate_refuses_check_and_dry_run(self):
        path = os.path.join(self.scratch(), "t-agent.md")
        write_bytes(path, LEGACY.encode("ascii"))
        self.assertEqual(run("--agent", path, "--migrate", "--check")[0], 2)


# --- TA-07 -----------------------------------------------------------------------

class TestAllOrNothing(CompilerCase):

    def test_ta07_an_error_in_one_target_leaves_no_output_for_the_agent(self):
        code, result, root = self.single(source_text(tools=["read", "mcp:srv:tool"]))
        self.assertEqual(code, 1)
        self.assertEqual(tree(root), [])

    def test_ta07_a_failing_agent_stops_the_whole_run(self):
        base = self.scratch()
        sources, root = os.path.join(base, "src"), os.path.join(base, "out")
        write_bytes(os.path.join(sources, "good.md"), source_text(name="good").encode("ascii"))
        write_bytes(os.path.join(sources, "bad.md"),
                    source_text(name="bad", tools=["read", "mcp:srv:tool"]).encode("ascii"))
        code, result, _ = self.compile(sources, root)
        self.assertEqual(code, 1)
        self.assertEqual(tree(root), [])
        self.assertEqual(dict((item["name"], item["status"]) for item in result["agents"]),
                         {"bad": "error", "good": "skipped"})

    def test_ta07_a_write_failure_rolls_back_the_pair(self):
        base = self.scratch()
        sources, root = os.path.join(base, "src"), os.path.join(base, "out")
        write_bytes(os.path.join(sources, "t-agent.md"), source_text().encode("ascii"))
        real = ac._write_atomic
        calls = []

        def flaky(path, data):
            calls.append(path)
            if len(calls) == 2:
                raise OSError(28, "disk full")
            real(path, data)
        with mock.patch.object(ac, "_write_atomic", flaky):
            code, result, _ = self.compile(sources, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-WRITE-FAILED")
        self.assertEqual(len(calls), 2)
        self.assertEqual(tree(root), [])

    def test_ta07_a_write_failure_restores_the_previous_files(self):
        base = self.scratch()
        sources, root = os.path.join(base, "src"), os.path.join(base, "out")
        write_bytes(os.path.join(sources, "t-agent.md"), source_text().encode("ascii"))
        self.assertEqual(self.compile(sources, root)[0], 0)
        before = digest_tree(root)
        write_bytes(os.path.join(sources, "t-agent.md"),
                    source_text(body="# t-agent\n\nChanged.\n").encode("ascii"))
        real = ac._write_atomic
        calls = []

        def flaky(path, data):
            calls.append(path)
            if len(calls) == 2:
                raise OSError(28, "disk full")
            real(path, data)
        with mock.patch.object(ac, "_write_atomic", flaky):
            code, _, _ = self.compile(sources, root)
        self.assertEqual(code, 1)
        self.assertEqual(digest_tree(root), before)


# --- TA-08 -----------------------------------------------------------------------

class TestEmittedValues(CompilerCase):

    def frontmatter_lines(self, path):
        lines = normalized(path).decode("ascii").split("\n")
        return lines[1:lines.index("---", 1)]

    def test_ta08_every_emitted_frontmatter_value_is_one_json_value(self):
        root = self.scratch()
        self.fixtures(root)
        checked = 0
        for rel in tree(root):
            if "/agents/" not in rel:
                continue
            for line in self.frontmatter_lines(os.path.join(root, *rel.split("/"))):
                key, _, value = line.partition(": ")
                self.assertRegex(key, r"^[A-Za-z][A-Za-z0-9]*$")
                json.loads(value)
                ac.parse_value_strict(value)
                checked += 1
        self.assertGreater(checked, 50)

    def test_ta08_off_is_emitted_quoted(self):
        root = self.scratch()
        self.fixtures(root)
        for name in ("fx-gate-keeper", "fx-implementation", "fx-audit", "fx-discovery"):
            lines = self.frontmatter_lines(os.path.join(root, ".agents", "agents", name + ".md"))
            self.assertIn('commandExecutionPolicy: "off"', lines, name)
            self.assertNotIn("commandExecutionPolicy: off", lines, name)

    def test_ta08_description_with_quotes_and_backslashes_survives(self):
        text = source_text(description='Say "hi" and keep a back\\slash. Spawn it.')
        code, result, root = self.single(text)
        self.assertEqual(code, 0, result)
        for rel in (".claude/agents/t-agent.md", ".agents/agents/t-agent.md"):
            lines = self.frontmatter_lines(os.path.join(root, *rel.split("/")))
            values = dict(line.partition(": ")[::2] for line in lines)
            self.assertEqual(json.loads(values["description"]),
                             'Say "hi" and keep a back\\slash. Spawn it.')

    def test_ta08_a_multi_line_description_is_refused(self):
        code, result, _ = self.single(source_text(description="line one\nline two"))
        self.assertError(result, "E-SRC-SCHEMA", "$.description")


# --- TA-09 -----------------------------------------------------------------------

class TestReaderFuzz(unittest.TestCase):

    def strict(self, text):
        return ac.parse_frontmatter_text(text, legacy=False)

    def test_ta09_constructs_outside_the_subset_are_rejected(self):
        bad = {
            "block list": 'tools:\n  - read',
            "block list item line": '- read',
            "block scalar pipe": 'description: |',
            "block scalar fold": 'description: >',
            "block scalar with text": 'description: |\n  text',
            "anchor": 'name: &a "x"',
            "alias": 'tools: *a',
            "tag": 'name: !!str x',
            "tag on string": 'name: !!str "x"',
            "duplicate key": 'name: "a"\nname: "b"',
            "tab indent": 'name: "a"\n\ttools: []',
            "tab after colon": 'name:\t"a"',
            "space indent": 'name: "a"\n tools: []',
            "multi-line string": 'description: "a\n  b"',
            "empty value": 'name:',
            "no space after colon": 'name:"a"',
            "comment line": '# note\nname: "a"',
            "blank line": 'name: "a"\n\ntools: []',
            "trailing comment": 'name: "a" # note',
            "quoted key": '"name": "a"',
            "trailing text": 'name: "a" "b"',
            "single quotes": "name: 'a'",
            "nan": 'limits: {"x": NaN}',
            "infinity": 'limits: {"x": Infinity}',
            "duplicate key in object": 'limits: {"a": 1, "a": 2}',
            "unclosed array": 'tools: ["a"',
            "trailing comma": 'tools: ["a",]',
            "key with space before colon": 'name : "a"',
        }
        for label, text in bad.items():
            with self.assertRaises(ac.ParseError, msg=label):
                self.strict(text)

    def test_ta09_every_bare_scalar_but_four_is_rejected(self):
        words = ["y", "Y", "n", "N", "yes", "Yes", "YES", "no", "No", "NO", "on", "On", "ON",
                 "off", "Off", "OFF", "True", "TRUE", "False", "FALSE", "NULL", "Null", "~",
                 "2026-01-01", "2026-01-01T10:00:00Z", "0755", "0o17", "0x1f", "007", "+1",
                 "1.5", "1e3", ".inf", ".nan", "12:30", "plain", "a-b", "cs-x", "-", "--",
                 "1_000", "0b1"]
        for word in words:
            with self.assertRaises(ac.ParseError, msg=word):
                self.strict("name: " + word)

    def test_ta09_the_four_bare_scalars_and_json_values_are_read(self):
        values = self.strict('a: true\nb: false\nc: null\nd: 0\ne: 42\nf: -7\n'
                             'g: "text"\nh: ["x", "y"]\ni: {"k": [1, 2.5, null]}\nj: ""')
        self.assertEqual(values, {"a": True, "b": False, "c": None, "d": 0, "e": 42, "f": -7,
                                  "g": "text", "h": ["x", "y"], "i": {"k": [1, 2.5, None]},
                                  "j": ""})

    def test_ta09_nothing_is_partially_read(self):
        for text in ('name: "a"\ntools: [read]', 'name: "a"\nname: "b"', 'name: "a"\n- item',
                     'name: "a"\nrole: yes'):
            with self.assertRaises(ac.ParseError):
                self.strict(text)

    def test_ta09_the_error_names_the_line(self):
        with self.assertRaises(ac.ParseError) as caught:
            self.strict('name: "a"\nrole: yes')
        self.assertEqual(caught.exception.line, 3)

    def test_ta09_deep_nesting_is_rejected_without_a_crash(self):
        with self.assertRaises(ac.ParseError):
            self.strict("a: " + "[" * 200 + "]" * 200)

    def test_ta09_legacy_mode_reads_plain_words_and_flow_lists_only(self):
        values, hits = ac.parse_frontmatter_lines(
            ["name: cs-x", "tools: [Read, Write]", "model: opus", "skills: []",
             "domain: engineering"], 2, True)
        self.assertEqual(values, {"name": "cs-x", "tools": ["Read", "Write"], "model": "opus",
                                  "skills": [], "domain": "engineering"})
        self.assertEqual([key for _, key in hits], ["name", "tools", "model", "domain"])
        for text in ("name: yes", "name: ~", "name: 0755", "name: 2026-01-01", "name: {bad",
                     'name: "unterminated', "name: [a,, b]", "name: &anchor x", "name: *alias",
                     "name: !tag x", "name: a # comment"):
            with self.assertRaises(ac.ParseError, msg=text):
                ac.parse_frontmatter_lines([text], 2, True)

    def test_ta09_a_body_marker_must_be_closed(self):
        for body in ("<!-- only:claude -->\nx\n", "<!-- /only -->\n",
                     "<!-- only:claude -->\n<!-- only:antigravity -->\n<!-- /only -->\n",
                     "<!-- only:gemini -->\nx\n<!-- /only -->\n"):
            with self.assertRaises(ac.ParseError, msg=body):
                ac.split_sections(body, 1)


# --- TA-10 -----------------------------------------------------------------------

class TestRetiredFlag(CompilerCase):

    def test_ta10_the_retired_flag_fails_with_e_retired_flag(self):
        base = self.scratch()
        target = os.path.join(base, "catalog.json")
        code, out, err = run("--output-antigravity-json", target)
        self.assertEqual(code, 1)
        self.assertIn("E-RETIRED-FLAG", err)
        self.assertIn("section 2.4", err)
        self.assertFalse(os.path.exists(target))
        self.assertEqual(os.listdir(base), [])

    def test_ta10_the_retired_flag_also_fails_beside_valid_arguments(self):
        root = self.scratch()
        code, out, err = run("--sources", SOURCES, "--all", "--root", root,
                             "--output-antigravity-json", os.path.join(root, "x.json"), "--json")
        result = json.loads(out)
        self.assertEqual(code, 1)
        self.assertEqual([item["code"] for item in result["errors"]], ["E-RETIRED-FLAG"])
        self.assertEqual(tree(root), [])

    def test_ta10_the_catalog_path_is_gone_from_the_code(self):
        with open(CLI, "r") as handle:
            text = handle.read()
        self.assertNotIn("compile_for_antigravity", text)
        self.assertNotIn("define_subagent", text)
        self.assertNotIn("model_map", text)


# --- TA-11 -----------------------------------------------------------------------

class TestLaunchLines(CompilerCase):

    def test_ta11_unattended_claude_code_gets_the_one_line(self):
        root = self.scratch()
        self.fixtures(root)
        orchestrator = self.entry(root, "fx-orchestrator")["launch"]
        self.assertEqual(
            orchestrator["claude-code"]["unattended"],
            "claude -p --agent fx-orchestrator --permission-mode dontAsk "
            "--settings {manifest_rules} --permission-prompts none --max-turns 60 "
            "--max-budget-usd 8 --output-format json")
        discovery = self.entry(root, "fx-discovery")["launch"]
        self.assertEqual(
            discovery["claude-code"]["unattended"],
            "claude -p --agent fx-discovery --permission-mode dontAsk "
            "--settings {manifest_rules} --permission-prompts none --max-turns 20 "
            "--max-budget-usd 1.5 --output-format json")

    def test_ta11_unattended_antigravity_is_not_offered(self):
        root = self.scratch()
        self.fixtures(root)
        for name in ("fx-orchestrator", "fx-discovery"):
            entry = self.entry(root, name)
            self.assertEqual(entry["launch"]["antigravity"]["unattended"], "not-offered:D-24")
            self.assertEqual(entry["fields"]["session_types.unattended"]["antigravity"],
                             "not-offered:D-24")
            self.assertEqual(entry["fields"]["session_types.unattended"]["claude-code"],
                             "launch-line")

    def test_ta11_supervised_and_gate_have_a_launch_text_and_no_unattended_line(self):
        root = self.scratch()
        self.fixtures(root)
        entry = self.entry(root, "fx-audit")
        self.assertEqual(sorted(entry["launch"]["claude-code"]), ["gate", "supervised"])
        self.assertIn("Manual mode", entry["launch"]["claude-code"]["gate"])
        self.assertIn("Request review", entry["launch"]["antigravity"]["gate"])

    def test_ta11_unattended_without_a_usd_budget_is_e_limits_missing(self):
        text = source_text(role="discovery", session_types=["unattended"], tools=["read"],
                           limits={"max_turns": 9})
        code, result, root = self.single(text)
        self.assertEqual(code, 1)
        self.assertError(result, "E-LIMITS-MISSING", "$.limits.budget.usd")
        self.assertEqual(tree(root), [])

    def test_ta11_a_seconds_ceiling_alone_does_not_satisfy_the_rule(self):
        text = source_text(role="discovery", session_types=["unattended"], tools=["read"],
                           limits={"max_turns": 9, "budget": {"seconds": 60}})
        code, result, _ = self.single(text)
        self.assertError(result, "E-LIMITS-MISSING", "$.limits.budget.usd")

    def test_ta11_a_gate_keeper_never_gets_an_unattended_line(self):
        root = self.scratch()
        self.fixtures(root)
        self.assertNotIn("unattended", self.entry(root, "fx-gate-keeper")["launch"]["claude-code"])


# --- TA-12 -----------------------------------------------------------------------

class TestDeclaredSourcesOnly(CompilerCase):

    def test_ta12_hand_written_agents_are_neither_read_nor_overwritten(self):
        root = self.scratch()
        hand_written = {}
        for stem in ("cs-hand-written-one", "cs-hand-written-two"):
            name = stem + ".md"
            data = ("---\nname: %s\ndescription: A hand-written agent.\n---\n\n"
                    "Written by a person, not by the compiler.\n" % stem).encode("ascii")
            write_bytes(os.path.join(root, ".claude", "agents", name), data)
            hand_written[name] = data
        self.assertGreaterEqual(len(hand_written), 1)
        seen = []
        real = ac.read_source_text

        def spy(path):
            seen.append(os.path.abspath(path))
            return real(path)
        with mock.patch.object(ac, "read_source_text", spy):
            code, result, _ = self.fixtures(root)
        self.assertEqual(code, 0, result)
        self.assertEqual(len(seen), 5)
        for path in seen:
            self.assertTrue(path.startswith(os.path.abspath(SOURCES)), path)
        for name, data in hand_written.items():
            self.assertEqual(read_bytes(os.path.join(root, ".claude", "agents", name)), data)
        names = [item["name"] for item in self.report(root)["agents"]]
        self.assertEqual([n for n in names if n.startswith("cs-")], [])
        check_code, check_result, _ = self.fixtures(root, "--check")
        self.assertEqual(check_code, 0, check_result)

    def test_ta12_a_source_that_would_overwrite_a_hand_written_agent_is_refused(self):
        base = self.scratch()
        sources, root = os.path.join(base, "src"), os.path.join(base, "out")
        name = "cs-agent-designer"
        write_bytes(os.path.join(sources, name + ".md"),
                    source_text(name=name).encode("ascii"))
        original = ("---\nname: %s\ndescription: A hand-written agent.\n---\n\n"
                    "Written by a person, not by the compiler.\n" % name).encode("ascii")
        write_bytes(os.path.join(root, ".claude", "agents", name + ".md"), original)
        code, result, _ = self.compile(sources, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/agents/%s.md" % name)
        self.assertEqual(read_bytes(os.path.join(root, ".claude", "agents", name + ".md")),
                         original)

    def test_ta12_a_source_inside_the_output_folder_is_refused(self):
        root = self.scratch()
        path = os.path.join(root, ".claude", "agents", "t-agent.md")
        write_bytes(path, source_text().encode("ascii"))
        code, out, _ = run("--agent", path, "--root", root, "--json")
        result = json.loads(out)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/agents/t-agent.md")

    def test_ta12_all_needs_declared_folders(self):
        self.assertEqual(run("--all")[0], 2)
        self.assertEqual(run("--sources", SOURCES)[0], 2)
        self.assertEqual(run()[0], 2)
        self.assertEqual(run("--all", "--sources", os.path.join(self.scratch(), "none"))[0], 2)

    def test_ta12_an_empty_folder_is_a_usage_error_not_a_pass(self):
        self.assertEqual(run("--all", "--sources", self.scratch(), "--root", self.scratch())[0], 2)

    def test_ta12_the_repository_is_untouched_by_a_run_with_root(self):
        root = self.scratch()
        self.fixtures(root)
        self.assertEqual(self.hub_state(), self.hub_before)


# --- skills, targets and the command line -----------------------------------------

class TestSkillsAndOptions(CompilerCase):

    def test_skills_are_copied_into_both_discovery_folders(self):
        root = self.scratch()
        self.assertEqual(self.fixtures(root)[0], 0)
        for harness_dir in (".claude", ".agents"):
            for rel in ("SKILL.md", "references/notes.md"):
                copy_path = os.path.join(root, harness_dir, "skills", "fx-skill", *rel.split("/"))
                self.assertEqual(read_bytes(copy_path),
                                 read_bytes(os.path.join(SKILLS, "fx-skill", *rel.split("/"))))
        entry = self.entry(root, "fx-discovery")
        self.assertEqual(entry["skills"], ["skills/fx-skill"])
        text = read_bytes(os.path.join(root, ".claude", "agents", "fx-discovery.md")).decode("ascii")
        self.assertIn('skills: ["fx-skill"]', text)

    def test_skill_caches_are_not_copied(self):
        base = self.scratch()
        skills = os.path.join(base, "skills")
        write_bytes(os.path.join(skills, "s1", "SKILL.md"), b"---\nname: s1\n---\n")
        write_bytes(os.path.join(skills, "s1", "scripts", "__pycache__", "x.pyc"), b"x")
        write_bytes(os.path.join(skills, "s1", "scripts", "tool.py"), b"print('x')\n")
        write_bytes(os.path.join(base, "src", "t-agent.md"),
                    source_text(skills=["skills/s1"]).encode("ascii"))
        root = os.path.join(base, "out")
        code, result, _ = self.compile(os.path.join(base, "src"), root, "--skills-dir", skills)
        self.assertEqual(code, 0, result)
        self.assertIn(".claude/skills/s1/scripts/tool.py", tree(root))
        self.assertEqual([rel for rel in tree(root) if "__pycache__" in rel], [])

    def test_a_skill_registered_in_both_folders_without_a_source_is_accepted(self):
        base = self.scratch()
        root = os.path.join(base, "out")
        for folder in (".claude", ".agents"):
            write_bytes(os.path.join(root, folder, "skills", "pre", "SKILL.md"), b"x\n")
        write_bytes(os.path.join(base, "src", "t-agent.md"),
                    source_text(skills=["skills/pre"]).encode("ascii"))
        code, result, _ = self.compile(os.path.join(base, "src"), root)
        self.assertEqual(code, 0, result)

    def test_a_skill_registered_in_one_folder_only_is_missing(self):
        base = self.scratch()
        root = os.path.join(base, "out")
        write_bytes(os.path.join(root, ".claude", "skills", "pre", "SKILL.md"), b"x\n")
        write_bytes(os.path.join(base, "src", "t-agent.md"),
                    source_text(skills=["skills/pre"]).encode("ascii"))
        code, result, _ = self.compile(os.path.join(base, "src"), root)
        self.assertError(result, "E-SKILL-MISSING", "$.skills[0]")

    def test_target_claude_writes_only_the_claude_side(self):
        root = self.scratch()
        code, result, _ = self.fixtures(root, "--target", "claude")
        self.assertEqual(code, 0, result)
        self.assertEqual([rel for rel in tree(root) if rel.startswith(".agents")], [])
        for item in self.report(root)["agents"]:
            self.assertEqual(sorted(item["outputs"]), ["claude-code"])
            for field, per_harness in item["fields"].items():
                self.assertEqual(sorted(per_harness), ["claude-code"], field)

    def test_target_antigravity_writes_only_the_antigravity_side(self):
        root = self.scratch()
        code, result, _ = self.fixtures(root, "--target", "antigravity")
        self.assertEqual(code, 0, result)
        self.assertEqual([rel for rel in tree(root) if rel.startswith(".claude")], [])

    def test_agent_option_compiles_one_declared_file(self):
        root = self.scratch()
        code, out, _ = run("--agent", os.path.join(SOURCES, "fx-audit.md"), "--root", root,
                           "--json")
        self.assertEqual(code, 0, out)
        self.assertEqual(tree(root), [".agents/agents/fx-audit.md", ".claude/agents/fx-audit.md",
                                      "scripts/harness/compile-report.json"])

    def test_report_option_moves_the_report(self):
        root = self.scratch()
        report = os.path.join(self.scratch(), "elsewhere.json")
        code, result, _ = self.fixtures(root, "--report", report)
        self.assertEqual(code, 0)
        self.assertTrue(os.path.isfile(report))
        self.assertFalse(os.path.exists(os.path.join(root, *REPORT_REL)))

    def test_json_output_is_ascii_and_stable(self):
        first, second = self.scratch(), self.scratch()
        out_a = run("--sources", SOURCES, "--all", "--root", first, "--skills-dir", SKILLS,
                    "--json")[1]
        out_b = run("--sources", SOURCES, "--all", "--root", first, "--skills-dir", SKILLS,
                    "--json")[1]
        out_a.encode("ascii")
        json.loads(out_a)
        self.assertEqual(out_a.replace("written", "unchanged"), out_b)
        self.assertNotEqual(first, second)

    def test_text_output_is_ascii(self):
        root = self.scratch()
        code, out, err = run("--sources", SOURCES, "--all", "--root", root,
                             "--skills-dir", SKILLS)
        out.encode("ascii")
        self.assertIn("[COMPILER] 5 agent(s)", out)

    def test_command_line_help_and_exit_codes(self):
        done = subprocess.run([sys.executable, "-B", CLI, "--help"], stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE)
        self.assertEqual(done.returncode, 0)
        text = done.stdout.decode("ascii")
        for flag in ("--sources", "--all", "--agent", "--target", "--root", "--check",
                     "--dry-run", "--migrate", "--strict-warnings", "--json", "--report"):
            self.assertIn(flag, text)
        root = self.scratch()
        done = subprocess.run([sys.executable, "-B", CLI, "--sources", SOURCES, "--all", "--root", root,
                               "--skills-dir", SKILLS, "--check", "--json"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(done.returncode, 1)
        json.loads(done.stdout.decode("ascii"))

    def test_the_agent_name_is_the_file_stem_in_the_label(self):
        code, result, root = self.single(source_text())
        self.assertEqual(self.entry(root, "t-agent")["source"], "src/t-agent.md")

    def test_a_body_with_no_trailing_newline_gets_one(self):
        code, result, root = self.single(source_text(body="# t-agent\n\nNo newline"))
        self.assertEqual(code, 0, result)
        data = read_bytes(os.path.join(root, ".claude", "agents", "t-agent.md"))
        self.assertTrue(data.endswith(b"No newline\n"))

    def test_extras_are_passed_through_in_sorted_order(self):
        text = source_text(extras={"claude": {"effort": "high", "background": True,
                                              "color": "blue", "omitClaudeMd": False}})
        code, result, root = self.single(text)
        self.assertEqual(code, 0, result)
        data = read_bytes(os.path.join(root, ".claude", "agents", "t-agent.md")).decode("ascii")
        order = [line.split(":")[0] for line in data.split("\n")[1:12] if ": " in line]
        self.assertEqual(order[-4:], ["background", "color", "effort", "omitClaudeMd"])
        self.assertIn("omitClaudeMd: false", data)

    def test_the_isolation_default_is_none(self):
        code, result, root = self.single(source_text(isolation=DROP))
        self.assertEqual(code, 0, result)
        entry = self.entry(root, "t-agent")
        self.assertEqual(entry["isolation"], "none")
        self.assertEqual(entry["fields"]["isolation"],
                         {"claude-code": "mapped:none", "antigravity": "mapped:none"})
        data = read_bytes(os.path.join(root, ".claude", "agents", "t-agent.md")).decode("ascii")
        self.assertNotIn("isolation:", data)


# --- OI-08: declared absence of a tool class (SC-5) -------------------------------

class TestAbsentTools(CompilerCase):

    def warning_keys(self, entry):
        return sorted((item["code"], item["harness"], item["field"])
                      for item in entry["warnings"] if item["code"] == "W-TOOL-ABSENT")

    def tools_line(self, root, harness_dir, name="t-agent"):
        path = os.path.join(root, harness_dir, "agents", name + ".md")
        lines = read_bytes(path).decode("ascii").split("\n")
        return [line for line in lines if line.startswith("tools:")][0]

    def test_a_declared_absence_compiles_with_w_tool_absent(self):
        code, result, root = self.single(source_text(tools=["read", "search"]))
        self.assertEqual(code, 0, result)
        self.assertEqual(self.tools_line(root, ".agents"), 'tools: ["view_file"]')
        self.assertEqual(self.tools_line(root, ".claude"), 'tools: ["Read", "Grep", "Glob"]')
        entry = self.entry(root, "t-agent")
        self.assertEqual(self.warning_keys(entry),
                         [("W-TOOL-ABSENT", "antigravity", "tools.search")])
        self.assertIn(("W-TOOL-ABSENT", "antigravity", "tools.search"),
                      [(item["code"], item["harness"], item["field"])
                       for item in result["warnings"]])
        self.assertEqual(entry["fields"]["tools"],
                         {"claude-code": "mapped:tools", "antigravity": "mapped:tools"})
        self.assertEqual(entry["tools"], ["read", "search"])

    def test_the_warning_reaches_stdout_in_text_mode(self):
        base = self.scratch()
        write_bytes(os.path.join(base, "src", "t-agent.md"),
                    source_text(tools=["read", "search"]).encode("ascii"))
        code, out, _ = run("--sources", os.path.join(base, "src"), "--all", "--root",
                           os.path.join(base, "out"))
        self.assertEqual(code, 0)
        self.assertIn("[WARN] W-TOOL-ABSENT t-agent tools.search (antigravity)", out)

    def test_strict_warnings_fail_on_a_declared_absence(self):
        code, result, _ = self.single(source_text(tools=["read", "search"]), "t-agent",
                                      "--strict-warnings")
        self.assertEqual(code, 1)

    def test_read_only_roles_keep_view_file_and_get_no_substitute(self):
        code, result, root = self.single(source_text(role="discovery", tools=["read", "search"]),
                                         "t-agent", "--target", "antigravity")
        self.assertEqual(code, 0, result)
        line = self.tools_line(root, ".agents")
        self.assertEqual(line, 'tools: ["view_file"]')
        self.assertNotIn("run_command", line)

    def test_every_class_of_the_antigravity_vocabulary_maps_as_declared(self):
        code, result, root = self.single(source_text(tools=list(ac.CLASSES)), "t-agent",
                                         "--target", "antigravity")
        self.assertEqual(code, 0, result)
        self.assertEqual(
            self.tools_line(root, ".agents"),
            'tools: ["view_file", "replace_file_content", "write_to_file", "run_command", '
            '"read_url_content", "search_web", "invoke_subagent", "ask_question"]')
        self.assertEqual(self.warning_keys(self.entry(root, "t-agent")),
                         [("W-TOOL-ABSENT", "antigravity", "tools.internal"),
                          ("W-TOOL-ABSENT", "antigravity", "tools.search"),
                          ("W-TOOL-ABSENT", "antigravity", "tools.web_write")])

    def test_an_empty_entry_without_absent_stays_e_tool_unmapped(self):
        def undeclare(name, doc):
            if name == "tool-names":
                del doc["harnesses"]["antigravity"]["search"]["absent"]
        code, result, root = self.single(source_text(tools=["read", "search"]), "t-agent",
                                         "--tables", self.tables_copy(undeclare))
        self.assertEqual(code, 1)
        self.assertError(result, "E-TOOL-UNMAPPED", "$.tools[1]", "antigravity")
        self.assertEqual(tree(root), [])

        def blank_edit(name, doc):
            if name == "tool-names":
                doc["harnesses"]["antigravity"]["edit"] = {"names": [], "evidence": "none"}
        code, result, _ = self.single(source_text(tools=["read", "edit"]), "t-agent",
                                      "--tables", self.tables_copy(blank_edit))
        self.assertError(result, "E-TOOL-UNMAPPED", "$.tools[1]", "antigravity")

    def test_a_class_declared_absent_that_lists_names_is_an_invalid_table(self):
        def contradict(name, doc):
            if name == "tool-names":
                doc["harnesses"]["antigravity"]["read"]["absent"] = True
        code, result, _ = self.single(source_text(), "t-agent", "--tables",
                                      self.tables_copy(contradict))
        self.assertError(result, "E-TABLE-INVALID")

    def test_absent_must_be_a_boolean(self):
        def stringly(name, doc):
            if name == "tool-names":
                doc["harnesses"]["antigravity"]["search"]["absent"] = "yes"
        code, result, _ = self.single(source_text(), "t-agent", "--tables",
                                      self.tables_copy(stringly))
        self.assertError(result, "E-TABLE-INVALID")

    def test_absence_on_claude_code_is_reported_the_same_way(self):
        code, result, root = self.single(source_text(tools=["read", "web_write"]))
        self.assertEqual(code, 0, result)
        self.assertEqual(self.warning_keys(self.entry(root, "t-agent")),
                         [("W-TOOL-ABSENT", "antigravity", "tools.web_write"),
                          ("W-TOOL-ABSENT", "claude-code", "tools.web_write")])
        self.assertEqual(self.tools_line(root, ".claude"), 'tools: ["Read"]')

    def test_the_tools_no_class_maps_are_never_granted(self):
        tables = ac.load_tables(TABLES)
        granted = set()
        for harness in ac.HARNESSES:
            for cls in ac.CLASSES:
                granted.update(tables["tool-names"]["harnesses"][harness][cls]["names"])
        for name in ("manage_task", "schedule", "define_subagent", "manage_subagents",
                     "send_message"):
            self.assertNotIn(name, granted)
        self.assertIn("run_command", granted)

    def test_the_golden_fixtures_do_not_depend_on_an_absent_class(self):
        for item in self.report(GOLDEN)["agents"]:
            self.assertEqual([w for w in item["warnings"] if w["code"] == "W-TOOL-ABSENT"], [])


# --- correction pass 1: run level, report merge, skill guard, new rules ------------

def changed_source(sources, name):
    write_bytes(os.path.join(sources, name + ".md"),
                source_text(name=name, body="# %s\n\nChanged.\n" % name).encode("ascii"))


class TestRunLevel(CompilerCase):
    """R-01: a run is all-or-nothing, and the report is merged and never cut."""

    def two_agents(self, base):
        sources, root = os.path.join(base, "src"), os.path.join(base, "out")
        write_bytes(os.path.join(sources, "a-one.md"), source_text(name="a-one").encode("ascii"))
        write_bytes(os.path.join(sources, "a-two.md"),
                    source_text(name="a-two", role="audit", tools=["read"]).encode("ascii"))
        return sources, root

    def test_a_failing_run_leaves_the_previous_outputs_and_report_untouched(self):
        base = self.scratch()
        sources, root = self.two_agents(base)
        self.assertEqual(self.compile(sources, root)[0], 0)
        before = digest_tree(root)
        changed_source(sources, "a-one")
        write_bytes(os.path.join(sources, "bad.md"),
                    source_text(name="bad", tools=["read", "mcp:srv:tool"]).encode("ascii"))
        code, result, _ = self.compile(sources, root)
        self.assertEqual(code, 1)
        self.assertEqual(digest_tree(root), before)

    def test_an_agent_run_merges_into_the_report(self):
        base = self.scratch()
        sources, root = self.two_agents(base)
        self.assertEqual(self.compile(sources, root)[0], 0)
        before = self.report(root)
        changed_source(sources, "a-one")
        code, out, _ = run("--agent", os.path.join(sources, "a-one.md"), "--root", root, "--json")
        self.assertEqual(code, 0, out)
        after = self.report(root)
        self.assertEqual([item["name"] for item in after["agents"]], ["a-one", "a-two"])
        self.assertNotEqual(after["agents"][0]["source_sha256"],
                            before["agents"][0]["source_sha256"])
        self.assertEqual(after["agents"][1], before["agents"][1])
        self.assertEqual(self.compile(sources, root, "--check")[0], 0)

    def test_a_narrowed_target_keeps_the_other_half_of_each_entry(self):
        base = self.scratch()
        sources, root = self.two_agents(base)
        self.assertEqual(self.compile(sources, root)[0], 0)
        before = self.entry(root, "a-one")
        changed_source(sources, "a-one")
        code, result, _ = self.compile(sources, root, "--target", "claude")
        self.assertEqual(code, 0, result)
        after = self.entry(root, "a-one")
        self.assertEqual(sorted(after["outputs"]), ["antigravity", "claude-code"])
        self.assertEqual(after["outputs"]["antigravity"], before["outputs"]["antigravity"])
        self.assertNotEqual(after["outputs"]["claude-code"], before["outputs"]["claude-code"])
        for field in ("model_tier", "limits.max_turns", "tools"):
            self.assertEqual(after["fields"][field]["antigravity"],
                             before["fields"][field]["antigravity"])
        self.assertEqual(after["launch"]["antigravity"], before["launch"]["antigravity"])
        self.assertEqual([w for w in after["warnings"] if w["harness"] == "antigravity"],
                         [w for w in before["warnings"] if w["harness"] == "antigravity"])
        self.assertEqual(self.compile(sources, root, "--target", "claude", "--check")[0], 0)
        code, result, _ = self.compile(sources, root, "--check")
        self.assertEqual(code, 1)
        self.assertIn(".agents/agents/a-one.md", [item["path"] for item in result["drift"]])

    def test_entries_of_agents_outside_the_run_are_kept(self):
        base = self.scratch()
        sources, root = self.two_agents(base)
        self.assertEqual(self.compile(sources, root)[0], 0)
        other = os.path.join(base, "other")
        write_bytes(os.path.join(other, "a-one.md"), read_bytes(os.path.join(sources, "a-one.md")))
        # A run that names a source (--agent) leaves the other agents alone; an --all run
        # removes the agents whose source it no longer declares (TestRemoval).
        code, out, _ = run("--agent", os.path.join(other, "a-one.md"), "--root", root, "--json")
        self.assertEqual(code, 0, out)
        self.assertEqual([item["name"] for item in self.report(root)["agents"]],
                         ["a-one", "a-two"])

    def test_an_invalid_existing_report_aborts_a_compile_and_is_drift_in_a_check(self):
        base = self.scratch()
        sources, root = self.two_agents(base)
        path = os.path.join(root, *REPORT_REL)
        for text in (b"not json\n", b"{}\n"):
            write_bytes(path, text)
            code, result, _ = self.compile(sources, root)
            self.assertEqual(code, 1)
            self.assertError(result, "E-TABLE-INVALID")
            self.assertEqual(read_bytes(path), text)
            self.assertEqual(tree(root), ["scripts/harness/compile-report.json"])
            code, result, _ = self.compile(sources, root, "--check")
            self.assertEqual(code, 1)
            self.assertEqual(result["errors"], [])
            self.assertIn("scripts/harness/compile-report.json",
                          [item["path"] for item in result["drift"]])


class TestSkillGuard(CompilerCase):
    """R-02: the report records every registered skill file and guards the folders."""

    def compiled(self):
        root = self.scratch()
        self.assertEqual(self.fixtures(root)[0], 0)
        return root

    def test_every_registered_skill_file_has_its_sha256_in_the_report(self):
        root = self.compiled()
        expected = {}
        for rel in ("SKILL.md", "references/notes.md"):
            data = read_bytes(os.path.join(SKILLS, "fx-skill", *rel.split("/")))
            expected[rel] = hashlib.sha256(data).hexdigest()
        skills = self.report(root)["skills"]
        self.assertEqual(sorted(skills), ["fx-skill"])
        for harness in ("claude-code", "antigravity"):
            self.assertEqual(skills["fx-skill"][harness], expected)

    def test_a_narrowed_target_registers_and_records_one_harness_only(self):
        root = self.scratch()
        self.assertEqual(self.fixtures(root, "--target", "claude")[0], 0)
        self.assertEqual(sorted(self.report(root)["skills"]["fx-skill"]), ["claude-code"])
        self.assertEqual(self.fixtures(root, "--target", "antigravity")[0], 0)
        self.assertEqual(sorted(self.report(root)["skills"]["fx-skill"]),
                         ["antigravity", "claude-code"])

    def test_a_hand_written_skill_folder_is_not_overwritten(self):
        root = self.scratch()
        foreign = os.path.join(root, ".claude", "skills", "fx-skill", "SKILL.md")
        write_bytes(foreign, b"hand written\n")
        code, result, _ = self.fixtures(root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/skills/fx-skill", "claude-code")
        self.assertEqual(read_bytes(foreign), b"hand written\n")
        self.assertEqual(tree(root), [".claude/skills/fx-skill/SKILL.md"])

    def test_a_hand_edited_registered_file_blocks_the_next_compile(self):
        root = self.compiled()
        path = os.path.join(root, ".claude", "skills", "fx-skill", "SKILL.md")
        edited = read_bytes(path) + b"added by hand\n"
        write_bytes(path, edited)
        code, result, _ = self.fixtures(root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/skills/fx-skill", "claude-code")
        self.assertEqual(read_bytes(path), edited)
        code, result, _ = self.fixtures(root, "--check")
        self.assertEqual(code, 1)
        self.assertIn(".claude/skills/fx-skill/SKILL.md",
                      [item["path"] for item in result["drift"]])

    def test_a_file_added_to_a_registered_skill_is_drift_and_blocks_a_compile(self):
        root = self.compiled()
        write_bytes(os.path.join(root, ".agents", "skills", "fx-skill", "extra.md"), b"x\n")
        code, result, _ = self.fixtures(root, "--check")
        self.assertEqual(code, 1)
        self.assertIn({"path": ".agents/skills/fx-skill/extra.md", "state": "extra"},
                      result["drift"])
        code, result, _ = self.fixtures(root)
        self.assertError(result, "E-OUTPUT-FOREIGN", ".agents/skills/fx-skill", "antigravity")

    def test_a_file_that_left_the_source_is_removed_by_the_next_compile(self):
        base = self.scratch()
        skills = os.path.join(base, "skills")
        shutil.copytree(SKILLS, skills)
        sources, root = os.path.join(base, "src"), os.path.join(base, "out")
        write_bytes(os.path.join(sources, "t-agent.md"),
                    source_text(skills=["skills/fx-skill"]).encode("ascii"))
        self.assertEqual(self.compile(sources, root, "--skills-dir", skills)[0], 0)
        os.remove(os.path.join(skills, "fx-skill", "references", "notes.md"))
        orphans = [".agents/skills/fx-skill/references/notes.md",
                   ".claude/skills/fx-skill/references/notes.md"]
        code, result, _ = self.compile(sources, root, "--skills-dir", skills, "--check")
        self.assertEqual(code, 1)
        for rel in orphans:
            self.assertIn({"path": rel, "state": "extra"}, result["drift"])
            self.assertTrue(os.path.exists(os.path.join(root, *rel.split("/"))))
        code, result, _ = self.compile(sources, root, "--skills-dir", skills)
        self.assertEqual(code, 0, result)
        self.assertEqual(result["removed"], orphans)
        for rel in orphans:
            self.assertFalse(os.path.exists(os.path.join(root, *rel.split("/"))))
        self.assertFalse(os.path.isdir(os.path.join(root, ".claude", "skills", "fx-skill",
                                                    "references")))
        self.assertEqual(sorted(self.report(root)["skills"]["fx-skill"]["claude-code"]),
                         ["SKILL.md"])
        self.assertEqual(self.compile(sources, root, "--skills-dir", skills, "--check")[0], 0)
        self.assertEqual(self.compile(sources, root, "--skills-dir", skills)[0], 0)


class Killed(BaseException):
    """Stands for a hard kill: nothing in the compiler catches it, so nothing cleans up."""


class TestRemovalAndRecovery(CompilerCase):
    """HUB-TLG-102: removal of what the compiler owns, rollback of it, interrupted runs."""

    SKILL_ROOTS = (".claude/skills/fx-skill", ".agents/skills/fx-skill")

    def prepared(self):
        base = self.scratch()
        src, skills, root = (os.path.join(base, n) for n in ("src", "skills", "out"))
        shutil.copytree(SOURCES, src)
        shutil.copytree(SKILLS, skills)
        self.assertEqual(self.go(src, skills, root)[0], 0)
        return src, skills, root

    def go(self, src, skills, root, *extra):
        return self.compile(src, root, "--skills-dir", skills, *extra)[:2]

    def skill_users(self, src):
        return [n for n in sorted(os.listdir(src))
                if "skills/fx-skill" in read_bytes(os.path.join(src, n)).decode("ascii")]

    def change_skill(self, skills):
        os.remove(os.path.join(skills, "fx-skill", "references", "notes.md"))
        with open(os.path.join(skills, "fx-skill", "SKILL.md"), "ab") as handle:
            handle.write(b"\nOne more line.\n")

    def interrupted(self, src, skills, root, nth):
        """Run a compile that dies right after its nth write; True when it did."""
        real = ac._write_atomic
        count = [0]

        def patched(path, data):
            count[0] += 1
            real(path, data)
            if count[0] == nth:
                raise Killed()

        with mock.patch.object(ac, "_write_atomic", patched):
            try:
                self.go(src, skills, root)
            except Killed:
                return True
        return False

    def test_removed_sources_take_their_outputs_entries_and_orphan_skill_with_them(self):
        src, skills, root = self.prepared()
        gone = self.skill_users(src)
        self.assertTrue(gone)
        for name in gone:
            os.remove(os.path.join(src, name))
        code, result = self.go(src, skills, root, "--dry-run")
        self.assertEqual(code, 0, result)
        self.assertIn({"path": ".claude/agents/%s.md" % gone[0][:-3], "state": "extra"},
                      result["pending"])
        self.assertIn(".claude/agents/%s.md" % gone[0][:-3], tree(root))
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 0, result)
        left = tree(root)
        for name in gone:
            self.assertNotIn(".claude/agents/%s" % name, left)
            self.assertNotIn(".agents/agents/%s" % name, left)
        for folder in self.SKILL_ROOTS:
            self.assertFalse(os.path.exists(os.path.join(root, *folder.split("/"))))
        report = self.report(root)
        self.assertEqual([a["name"] for a in report["agents"] if a["name"] + ".md" in gone], [])
        self.assertNotIn("fx-skill", report["skills"])
        self.assertEqual(self.go(src, skills, root, "--check")[0], 0)

    def test_check_lists_removals_as_extra_drift_and_removes_nothing(self):
        src, skills, root = self.prepared()
        os.remove(os.path.join(src, self.skill_users(src)[0]))
        before = digest_tree(root)
        code, result = self.go(src, skills, root, "--check")
        self.assertEqual(code, 1)
        self.assertTrue([i for i in result["drift"] if i["state"] == "extra"])
        self.assertEqual(digest_tree(root), before)

    def test_an_agent_subset_run_removes_nothing_outside_its_own_skills(self):
        src, skills, root = self.prepared()
        before = digest_tree(root)
        one = os.path.join(src, sorted(os.listdir(src))[0])
        code, out, _ = run("--agent", one, "--root", root, "--skills-dir", skills, "--json")
        self.assertEqual(code, 0, out)
        self.assertEqual(digest_tree(root), before)

    def test_a_folder_the_report_does_not_record_survives_a_run(self):
        src, skills, root = self.prepared()
        for name in self.skill_users(src):
            os.remove(os.path.join(src, name))
        foreign = os.path.join(root, ".claude", "skills", "not-compiled", "keep.md")
        write_bytes(foreign, b"hand made\n")
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 0, result)
        self.assertEqual(read_bytes(foreign), b"hand made\n")

    def test_an_unrecorded_file_in_an_orphan_skill_folder_blocks_its_removal(self):
        src, skills, root = self.prepared()
        for name in self.skill_users(src):
            os.remove(os.path.join(src, name))
        hand = os.path.join(root, ".claude", "skills", "fx-skill", "hand.md")
        write_bytes(hand, b"by hand\n")
        before = digest_tree(root)
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/skills/fx-skill", "claude-code")
        self.assertEqual(digest_tree(root), before)

    def test_a_hand_edited_output_of_a_removed_agent_is_kept_and_refused(self):
        src, skills, root = self.prepared()
        name = self.skill_users(src)[0]
        os.remove(os.path.join(src, name))
        path = os.path.join(root, ".claude", "agents", name)
        write_bytes(path, read_bytes(path) + b"added by hand\n")
        before = digest_tree(root)
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/agents/%s" % name, "claude-code")
        self.assertEqual(digest_tree(root), before)

    def test_a_report_path_outside_the_agent_folder_is_never_removed(self):
        src, skills, root = self.prepared()
        victim = os.path.join(root, "victim.md")
        write_bytes(victim, b"keep\n")
        name = self.skill_users(src)[0]
        os.remove(os.path.join(src, name))
        report = os.path.join(root, *REPORT_REL)
        doc = load_json(report)
        for item in doc["agents"]:
            if item["name"] + ".md" == name:
                item["outputs"]["claude-code"]["path"] = "victim.md"
        write_bytes(report, (json.dumps(doc, indent=2) + "\n").encode("ascii"))
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN", "victim.md", "claude-code")
        self.assertEqual(read_bytes(victim), b"keep\n")

    def test_a_write_error_rolls_back_every_write_and_removal(self):
        for nth in (1, 2, 3):
            src, skills, root = self.prepared()
            self.change_skill(skills)
            os.remove(os.path.join(src, self.skill_users(src)[0]))
            before = digest_tree(root)
            real = ac._write_atomic
            count = [0]

            def patched(path, data):
                count[0] += 1
                if count[0] == nth:
                    raise OSError(13, "injected write failure")
                real(path, data)

            with mock.patch.object(ac, "_write_atomic", patched):
                code, result = self.go(src, skills, root)
            self.assertEqual(code, 1, nth)
            self.assertError(result, "E-WRITE-FAILED")
            self.assertEqual(digest_tree(root), before, nth)
            self.assertEqual(self.go(src, skills, root)[0], 0)
            self.assertEqual(self.go(src, skills, root, "--check")[0], 0)

    def test_a_removal_error_rolls_back_the_writes_and_the_removals_before_it(self):
        src, skills, root = self.prepared()
        self.change_skill(skills)
        before = digest_tree(root)
        real = os.remove
        count = [0]

        def patched(path):
            count[0] += 1
            if count[0] == 2:
                raise OSError(13, "injected removal failure")
            real(path)

        with mock.patch.object(ac.os, "remove", patched):
            code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-WRITE-FAILED")
        self.assertEqual(digest_tree(root), before)
        self.assertEqual(self.go(src, skills, root)[0], 0)

    def test_a_run_killed_at_any_write_is_recovered_by_the_next_compile(self):
        killed_at = 0
        for nth in range(1, 8):
            src, skills, root = self.prepared()
            self.change_skill(skills)
            if not self.interrupted(src, skills, root, nth):
                break
            killed_at += 1
            code, result = self.go(src, skills, root)
            self.assertEqual(code, 0, (nth, result["errors"]))
            self.assertEqual(self.go(src, skills, root, "--check")[0], 0, nth)
            self.assertFalse([p for p in tree(root) if p.endswith(".pending")], nth)
            self.assertFalse(os.path.exists(os.path.join(
                root, ".claude", "skills", "fx-skill", "references", "notes.md")))
        self.assertGreaterEqual(killed_at, 3)

    def test_a_hand_edit_after_an_interrupted_run_is_still_refused(self):
        for nth in (1, 2):
            src, skills, root = self.prepared()
            self.change_skill(skills)
            self.assertTrue(self.interrupted(src, skills, root, nth))
            path = os.path.join(root, ".claude", "skills", "fx-skill", "SKILL.md")
            edited = read_bytes(path) + b"added by hand\n"
            write_bytes(path, edited)
            code, result = self.go(src, skills, root)
            self.assertEqual(code, 1, nth)
            self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/skills/fx-skill", "claude-code")
            self.assertEqual(read_bytes(path), edited)

    def test_a_second_kill_does_not_forget_the_first(self):
        src, skills, root = self.prepared()
        self.change_skill(skills)
        self.assertTrue(self.interrupted(src, skills, root, 2))
        with open(os.path.join(skills, "fx-skill", "SKILL.md"), "ab") as handle:
            handle.write(b"Second change.\n")
        self.assertTrue(self.interrupted(src, skills, root, 3))
        self.assertEqual(self.go(src, skills, root)[0], 0)
        self.assertEqual(self.go(src, skills, root, "--check")[0], 0)

    def test_a_run_killed_while_removing_is_recovered(self):
        src, skills, root = self.prepared()
        self.change_skill(skills)
        real = os.remove

        def patched(path):
            real(path)
            raise Killed()

        with mock.patch.object(ac.os, "remove", patched):
            with self.assertRaises(Killed):
                self.go(src, skills, root)
        self.assertEqual(self.go(src, skills, root)[0], 0)
        self.assertEqual(self.go(src, skills, root, "--check")[0], 0)


class TestRollbackAndLinks(CompilerCase):
    """HUB-TLG-110: a failed restore is named; a link or junction under the root is refused."""

    def prepared(self):
        base = self.scratch()
        src, skills, root = (os.path.join(base, n) for n in ("src", "skills", "out"))
        shutil.copytree(SOURCES, src)
        shutil.copytree(SKILLS, skills)
        self.assertEqual(self.go(src, skills, root)[0], 0)
        return base, src, skills, root

    def go(self, src, skills, root, *extra):
        return self.compile(src, root, "--skills-dir", skills, *extra)[:2]

    def make_link(self, link, target):
        """A directory junction on Windows (no privilege needed), a symlink elsewhere."""
        if os.name == "nt":
            proc = subprocess.run(["cmd", "/c", "mklink", "/J", link, target],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            made = proc.returncode == 0
        else:
            try:
                os.symlink(target, link, target_is_directory=True)
                made = True
            except (OSError, NotImplementedError):
                made = False
        if not made:
            self.skipTest("cannot create a directory link on this machine")
        self.addCleanup(self.unlink, link)

    @staticmethod
    def unlink(link):
        if os.path.lexists(link):
            try:
                os.rmdir(link)
            except OSError:
                os.remove(link)

    def linked_skill(self):
        """A compiled root whose .claude/skills/fx-skill is a link to an identical outside copy."""
        base, src, skills, root = self.prepared()
        folder = os.path.join(root, ".claude", "skills", "fx-skill")
        outside = os.path.join(base, "outside", "fx-skill")
        shutil.copytree(folder, outside)
        shutil.rmtree(folder)
        self.make_link(folder, outside)
        return base, src, skills, root, folder, outside

    def test_a_failed_restore_is_named_and_the_rollback_is_not_claimed(self):
        base, src, skills, root = self.prepared()
        with open(os.path.join(skills, "fx-skill", "SKILL.md"), "ab") as handle:
            handle.write(b"\nChanged.\n")
        real = ac._write_atomic
        state = {"count": 0, "first": None}

        def patched(path, data):
            if not path.endswith(ac.PENDING_SUFFIX):
                state["count"] += 1
                if state["count"] == 1:
                    state["first"] = path
                elif state["count"] == 2:
                    raise OSError(13, "injected write failure")
                elif path == state["first"]:
                    raise OSError(13, "injected restore failure")
            real(path, data)

        with mock.patch.object(ac, "_write_atomic", patched):
            code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-WRITE-FAILED")
        message = [e["message"] for e in result["errors"] if e["code"] == "E-WRITE-FAILED"][0]
        rel = os.path.relpath(state["first"], root).replace(os.sep, "/")
        self.assertIn(rel, message)
        self.assertIn("incomplete", message)
        self.assertNotIn("every file of this run was rolled back", message)

    def test_a_complete_rollback_keeps_its_message(self):
        base, src, skills, root = self.prepared()
        with open(os.path.join(skills, "fx-skill", "SKILL.md"), "ab") as handle:
            handle.write(b"\nChanged.\n")
        real = ac._write_atomic
        count = [0]

        def patched(path, data):
            count[0] += 1
            if count[0] == 2:
                raise OSError(13, "injected write failure")
            real(path, data)

        with mock.patch.object(ac, "_write_atomic", patched):
            code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        message = [e["message"] for e in result["errors"] if e["code"] == "E-WRITE-FAILED"][0]
        self.assertIn("every file of this run was rolled back", message)
        self.assertNotIn("incomplete", message)

    def test_a_linked_skill_folder_is_refused_and_nothing_behind_it_changes(self):
        base, src, skills, root, folder, outside = self.linked_skill()
        os.remove(os.path.join(skills, "fx-skill", "references", "notes.md"))
        before = digest_tree(outside)
        for extra in ((), ("--check",)):
            code, result = self.go(src, skills, root, *extra)
            self.assertEqual(code, 1, extra)
            self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/skills/fx-skill", "claude-code")
            self.assertEqual(digest_tree(outside), before)
            self.assertTrue(os.path.lexists(folder))

    def test_a_linked_recorded_skill_folder_is_not_removed_through_the_link(self):
        base, src, skills, root, folder, outside = self.linked_skill()
        for name in sorted(os.listdir(src)):
            if "fx-skill" in read_bytes(os.path.join(src, name)).decode("ascii"):
                os.remove(os.path.join(src, name))
        before = digest_tree(outside)
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/skills/fx-skill", "claude-code")
        self.assertEqual(digest_tree(outside), before)
        self.assertTrue(os.path.lexists(folder))

    def test_a_linked_parent_of_an_agent_output_is_refused(self):
        base, src, skills, root = self.prepared()
        agents = os.path.join(root, ".claude", "agents")
        outside = os.path.join(base, "outside-agents")
        shutil.copytree(agents, outside)
        shutil.rmtree(agents)
        self.make_link(agents, outside)
        before = digest_tree(outside)
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertTrue(any(e["code"] == "E-OUTPUT-FOREIGN" for e in result["errors"]))
        self.assertEqual(digest_tree(outside), before)
        self.assertTrue(os.path.lexists(agents))

    def linked_subfolder(self):
        """A compiled root whose .claude/skills/fx-skill/references is a link to an outside copy."""
        base, src, skills, root = self.prepared()
        sub = os.path.join(root, ".claude", "skills", "fx-skill", "references")
        outside = os.path.join(base, "outside-references")
        shutil.copytree(sub, outside)
        shutil.rmtree(sub)
        self.make_link(sub, outside)
        return base, src, skills, root, sub, outside

    def test_a_link_below_a_recorded_skill_folder_is_refused_and_nothing_behind_it_changes(self):
        base, src, skills, root, sub, outside = self.linked_subfolder()
        os.remove(os.path.join(skills, "fx-skill", "references", "notes.md"))
        before = digest_tree(outside)
        for extra in ((), ("--check",)):
            code, result = self.go(src, skills, root, *extra)
            self.assertEqual(code, 1, extra)
            self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/skills/fx-skill", "claude-code")
            self.assertEqual(digest_tree(outside), before)
            self.assertTrue(os.path.lexists(sub))

    def test_a_link_below_a_recorded_skill_folder_is_not_removed_through_with_the_skill(self):
        base, src, skills, root, sub, outside = self.linked_subfolder()
        for name in sorted(os.listdir(src)):
            if "fx-skill" in read_bytes(os.path.join(src, name)).decode("ascii"):
                os.remove(os.path.join(src, name))
        before = digest_tree(outside)
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/skills/fx-skill", "claude-code")
        self.assertEqual(digest_tree(outside), before)
        self.assertTrue(os.path.lexists(sub))

    def test_a_link_pointing_inside_the_root_is_refused_with_and_without_isjunction(self):
        for label, patched in (("isjunction as is", False), ("isjunction removed", True)):
            base, src, skills, root = self.prepared()
            folder = os.path.join(root, ".claude", "skills", "fx-skill")
            inside = os.path.join(root, "mirror", "fx-skill")
            shutil.copytree(folder, inside)
            shutil.rmtree(folder)
            self.make_link(folder, inside)
            os.remove(os.path.join(skills, "fx-skill", "references", "notes.md"))
            before = digest_tree(inside)
            if patched:
                with mock.patch.object(os.path, "isjunction", None, create=True):
                    code, result = self.go(src, skills, root)
            else:
                code, result = self.go(src, skills, root)
            self.assertEqual(code, 1, label)
            self.assertError(result, "E-OUTPUT-FOREIGN", ".claude/skills/fx-skill", "claude-code")
            self.assertEqual(digest_tree(inside), before, label)
            self.assertTrue(os.path.lexists(folder), label)

    def test_a_link_in_a_source_skill_folder_is_never_entered(self):
        base, src, skills, root = self.prepared()
        outside = os.path.join(base, "outside-source")
        os.makedirs(outside)
        with open(os.path.join(outside, "secret.md"), "wb") as handle:
            handle.write(b"not part of the skill\n")
        self.make_link(os.path.join(skills, "fx-skill", "linked"), outside)
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 0, result)
        self.assertFalse(os.path.exists(os.path.join(root, ".claude", "skills", "fx-skill",
                                                     "linked")))

    def test_is_link_is_false_for_plain_paths_and_true_for_a_link(self):
        base, src, skills, root = self.prepared()
        self.assertFalse(ac.is_link(os.path.join(root, ".claude", "skills", "fx-skill")))
        self.assertFalse(ac.is_link(os.path.join(root, "not-yet")))
        outside = os.path.join(base, "elsewhere")
        os.makedirs(outside)
        link = os.path.join(root, "linked")
        self.make_link(link, outside)
        self.assertTrue(ac.is_link(link))
        with mock.patch.object(os.path, "isjunction", None, create=True):
            self.assertTrue(ac.is_link(link))

    def test_link_reason_is_none_for_plain_folders_and_names_a_link(self):
        base, src, skills, root = self.prepared()
        self.assertIsNone(ac.link_reason(root, ".claude/skills/fx-skill"))
        self.assertIsNone(ac.link_reason(root, ".claude/skills/not-yet"))
        outside = os.path.join(base, "elsewhere")
        os.makedirs(outside)
        self.make_link(os.path.join(root, "linked"), outside)
        self.assertIn("linked", ac.link_reason(root, "linked/inner/file.md"))


class TestCorrectionRules(CompilerCase):
    """R-03, R-05, Q5 and Q8 of correction pass 1."""

    def test_r03_e_tools_empty_when_every_class_is_absent_on_a_harness(self):
        text = source_text(role="discovery", tools=["search"])
        code, result, root = self.single(text)
        self.assertEqual(code, 1)
        self.assertError(result, "E-TOOLS-EMPTY", "$.tools", "antigravity")
        self.assertFalse(self.has_error(result, "E-TOOLS-EMPTY", None, "claude-code"))
        self.assertEqual(tree(root), [])
        code, result, root = self.single(text, "t-agent", "--target", "claude")
        self.assertEqual(code, 0, result)

    def test_r03_an_empty_source_tool_list_is_a_schema_error(self):
        code, result, _ = self.single(source_text(tools=[]))
        self.assertEqual(code, 1)
        self.assertTrue(any(item["code"] == "E-SRC-SCHEMA" and item["path"].startswith("$.tools")
                            for item in result["errors"]), result["errors"])

    def test_r05_background_is_refused_for_a_gate_keeper_and_for_the_gate_session(self):
        code, result, root = self.single(source_text(
            role="gate_keeper", tools=["read"], extras={"claude": {"background": True}}))
        self.assertEqual(code, 1)
        self.assertError(result, "E-ROLE-SESSION", "$.extras.claude.background")
        self.assertEqual(tree(root), [])
        code, result, _ = self.single(source_text(
            session_types=["supervised", "gate"], extras={"claude": {"background": True}}))
        self.assertError(result, "E-ROLE-SESSION", "$.extras.claude.background")

    def test_r05_background_is_fine_when_no_gate_is_involved(self):
        code, result, _ = self.single(source_text(extras={"claude": {"background": True}}))
        self.assertEqual(code, 0, result)
        code, result, _ = self.single(source_text(
            role="gate_keeper", tools=["read"], session_types=["supervised", "gate"],
            extras={"claude": {"background": False}}))
        self.assertEqual(code, 0, result)

    def test_q5_every_role_that_may_run_unattended_runs_dontask(self):
        spec = ac.load_tables(TABLES)["launch-profiles"]["harnesses"]["claude-code"]["unattended"]
        self.assertEqual(sorted(spec["permission_mode_by_role"]),
                         ["audit", "discovery", "implementation", "orchestrator"])
        self.assertEqual(set(spec["permission_mode_by_role"].values()), set(["dontAsk"]))
        self.assertIn("--settings {manifest_rules}", spec["line"])

    def test_q5_the_manifest_rules_placeholder_is_required(self):
        def drop(name, doc):
            if name == "launch-profiles":
                spec = doc["harnesses"]["claude-code"]["unattended"]
                spec["line"] = spec["line"].replace(" --settings {manifest_rules}", "")
        code, result, _ = self.single(source_text(), "t-agent", "--tables", self.tables_copy(drop))
        self.assertError(result, "E-TABLE-INVALID")

    def test_q5_the_placeholder_stays_open_in_the_report_and_the_other_slots_are_filled(self):
        root = self.scratch()
        self.fixtures(root)
        for name in ("fx-orchestrator", "fx-discovery"):
            line = self.entry(root, name)["launch"]["claude-code"]["unattended"]
            self.assertIn("--settings {manifest_rules}", line)
            for token in ("{name}", "{permission_mode}", "{max_turns}", "{usd}"):
                self.assertNotIn(token, line)

    def test_q8_a_strict_source_is_unaffected_and_legacy_needs_migrate(self):
        self.assertEqual(self.single(source_text())[0], 0)
        code, result, _ = self.single(LEGACY)
        self.assertEqual(code, 1)
        self.assertNotIn("W-LEGACY-LIST", [item["code"] for item in result["warnings"]])


class TestSchemaFiles(CompilerCase):
    """Q6: the table and report schemas are files in scripts/harness/schemas/."""

    NAMES = ("tool-names", "tier-map", "role-rules", "extras-allowed", "launch-profiles",
             "compile-report")

    def test_the_schemas_are_files_inside_rs1_and_the_compiler_embeds_none(self):
        for name in self.NAMES:
            path = os.path.join(SCRIPTS_DIR, "harness", "schemas", name + ".schema.json")
            self.assertTrue(os.path.isfile(path), path)
            self.assertEqual(schema_lite.schema_problems(schema_lite.load_file(path)), [])
        with open(CLI, "r") as handle:
            text = handle.read()
        self.assertNotIn("TABLE_SCHEMAS", text)
        self.assertNotIn("REPORT_SCHEMA = {", text)

    def test_lint_schemas_passes(self):
        done = subprocess.run([sys.executable, "-B", os.path.join(SCRIPTS_DIR, "contract_check.py"),
                               "lint-schemas"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual(done.returncode, 0, done.stdout.decode("ascii"))

    def test_a_missing_schema_file_aborts_the_run(self):
        with mock.patch.object(ac, "SCHEMAS_DIR", self.scratch()):
            code, result, root = self.single(source_text())
        self.assertEqual(code, 1)
        self.assertError(result, "E-TABLE-INVALID")
        self.assertEqual(tree(root), [])


def convert_endings(top, crlf):
    """What a checkout does: rewrite the line endings of every text file, binary files untouched."""
    for base, _, files in os.walk(top):
        for name in files:
            path = os.path.join(base, name)
            data = read_bytes(path)
            if b"\x00" in data:
                continue
            data = data.replace(b"\r\n", b"\n")
            write_bytes(path, data.replace(b"\n", b"\r\n") if crlf else data)


class TestLineEndingsAndReportLinks(CompilerCase):
    """HUB-TLG-301: skill files are line-ending independent; the report path and the source
    skill folders are link-checked."""

    BINARY = bytes(bytearray(range(256))) + b"\r\n\x00\r\nbinary tail\r\n"

    def prepared(self, crlf=False, compile_with=None):
        base = self.scratch()
        src, skills, root = (os.path.join(base, n) for n in ("src", "skills", "out"))
        shutil.copytree(SOURCES, src)
        shutil.copytree(SKILLS, skills)
        write_bytes(os.path.join(skills, "fx-skill", "asset.bin"), self.BINARY)
        if crlf:
            convert_endings(src, True)
            convert_endings(skills, True)
        if compile_with is None:
            self.assertEqual(self.go(src, skills, root)[0], 0)
        return base, src, skills, root

    def go(self, src, skills, root, *extra):
        return self.compile(src, root, "--skills-dir", skills, *extra)[:2]

    def make_link(self, link, target):
        if os.name == "nt":
            proc = subprocess.run(["cmd", "/c", "mklink", "/J", link, target],
                                  stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            made = proc.returncode == 0
        else:
            try:
                os.symlink(target, link, target_is_directory=True)
                made = True
            except (OSError, NotImplementedError):
                made = False
        if not made:
            self.skipTest("cannot create a directory link on this machine")
        self.addCleanup(self.unlink, link)

    @staticmethod
    def unlink(link):
        if os.path.lexists(link):
            try:
                os.rmdir(link)
            except OSError:
                os.remove(link)

    def checkout_round(self, first_crlf, then_crlf):
        base, src, skills, root = self.prepared(crlf=first_crlf)
        for top in (src, skills, root):
            convert_endings(top, then_crlf)
        self.assertEqual(self.go(src, skills, root, "--check")[0], 0)
        before = digest_tree(root)
        self.assertEqual(self.go(src, skills, root)[0], 0)
        self.assertEqual(digest_tree(root), before)

    def test_an_lf_compile_then_a_crlf_checkout_is_clean_and_writes_nothing(self):
        self.checkout_round(False, True)

    def test_a_crlf_compile_then_an_lf_checkout_is_clean_and_writes_nothing(self):
        self.checkout_round(True, False)

    def test_crlf_and_lf_sources_record_the_same_hashes(self):
        reports = []
        for crlf in (False, True):
            base, src, skills, root = self.prepared(crlf=crlf)
            reports.append(load_json(os.path.join(root, *REPORT_REL))["skills"])
        self.assertEqual(reports[0], reports[1])

    def test_a_binary_asset_is_copied_and_recorded_byte_for_byte(self):
        base, src, skills, root = self.prepared()
        for harness_dir in (".claude", ".agents"):
            copy = os.path.join(root, harness_dir, "skills", "fx-skill", "asset.bin")
            self.assertEqual(read_bytes(copy), self.BINARY)
        record = load_json(os.path.join(root, *REPORT_REL))["skills"]["fx-skill"]
        for harness in record:
            self.assertEqual(record[harness]["asset.bin"],
                             hashlib.sha256(self.BINARY).hexdigest())

    def raw_report(self, root):
        """Rewrite the skill records of a report with the raw-byte hashes of the CRLF files."""
        path = os.path.join(root, *REPORT_REL)
        doc = load_json(path)
        for name, per_harness in doc["skills"].items():
            for harness, files in per_harness.items():
                folder = os.path.join(root, *ac.SKILL_DIR[harness].split("/") + [name])
                for rel in files:
                    files[rel] = hashlib.sha256(
                        read_bytes(os.path.join(folder, *rel.split("/")))).hexdigest()
        write_bytes(path, (json.dumps(doc, indent=2, sort_keys=True) + "\n").encode("ascii"))

    def test_a_raw_hash_report_is_accepted_and_rewritten_in_either_checkout(self):
        for then_crlf in (True, False):
            base, src, skills, root = self.prepared(crlf=True)
            for top in (root,):
                convert_endings(top, True)
            self.raw_report(root)
            if not then_crlf:
                for top in (src, skills, root):
                    convert_endings(top, False)
            code, result = self.go(src, skills, root)
            self.assertEqual(code, 0, result["errors"])
            self.assertEqual(self.go(src, skills, root, "--check")[0], 0)

    def test_a_hand_edit_of_a_skill_copy_is_still_refused(self):
        base, src, skills, root = self.prepared()
        copy = os.path.join(root, ".claude", "skills", "fx-skill", "SKILL.md")
        with open(copy, "ab") as handle:
            handle.write(b"\r\nhand edit\r\n")
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN")

    def test_a_report_folder_that_is_a_link_is_refused(self):
        base, src, skills, root = self.prepared()
        harness = os.path.join(root, "scripts", "harness")
        outside = os.path.join(base, "outside-harness")
        shutil.copytree(harness, outside)
        shutil.rmtree(harness)
        self.make_link(harness, outside)
        with open(os.path.join(skills, "fx-skill", "SKILL.md"), "ab") as handle:
            handle.write(b"\nChanged so that the report must be rewritten.\n")
        before = digest_tree(outside)
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN")
        self.assertEqual(digest_tree(outside), before)

    def test_a_source_skill_folder_that_is_a_link_is_refused(self):
        base, src, skills, root = self.prepared(compile_with=False)
        real = os.path.join(base, "real-skill")
        shutil.move(os.path.join(skills, "fx-skill"), real)
        self.make_link(os.path.join(skills, "fx-skill"), real)
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertTrue([e for e in result["errors"] if "fx-skill" in e["message"]
                         and "junction" in e["message"]], result["errors"])
        self.assertEqual(tree(root), [])

    def test_a_link_inside_a_source_skill_is_named_and_never_copied(self):
        base, src, skills, root = self.prepared(compile_with=False)
        target = os.path.join(base, "inner-target")
        write_bytes(os.path.join(target, "extra.md"), b"outside content\n")
        self.make_link(os.path.join(skills, "fx-skill", "linked"), target)
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 0, result["errors"])
        self.assertTrue([w for w in result["warnings"] if w["code"] == "W-SKILL-LINK"
                         and "fx-skill/linked" in w["message"]], result["warnings"])
        self.assertFalse(os.path.exists(os.path.join(root, ".claude", "skills", "fx-skill",
                                                     "linked")))


class TestCycleTwoDefects(TestLineEndingsAndReportLinks):
    """HUB-TLG-301 cycle 2 (HUB-SEC-301-02 to 06). Inherits the helpers, not the tests."""

    def prepared_with(self, name, data):
        base, src, skills, root = self.prepared(compile_with=False)
        write_bytes(os.path.join(skills, "fx-skill", name), data)
        return base, src, skills, root

    def test_a_doubled_cr_source_is_stable_on_the_second_compile_and_check(self):
        base, src, skills, root = self.prepared_with("odd.md", b"one\r\r\ntwo\r\r\n")
        self.assertEqual(self.go(src, skills, root)[0], 0)
        before = digest_tree(root)
        self.assertEqual(self.go(src, skills, root, "--check")[0], 0)
        self.assertEqual(self.go(src, skills, root)[0], 0)
        self.assertEqual(digest_tree(root), before)

    def test_a_file_link_in_a_source_skill_is_named_and_never_copied(self):
        base, src, skills, root = self.prepared(compile_with=False)
        write_bytes(os.path.join(skills, "fx-skill", "alias.md"), b"link target\n")
        real = os.path.islink
        linked = os.path.join(skills, "fx-skill", "alias.md")
        patched = lambda p: os.path.normcase(p) == os.path.normcase(linked) or real(p)
        os.path.islink = patched
        try:
            code, result = self.go(src, skills, root)
        finally:
            os.path.islink = real
        self.assertEqual(code, 0, result["errors"])
        self.assertTrue([w for w in result["warnings"] if w["code"] == "W-SKILL-LINK"
                         and "fx-skill/alias.md" in w["message"]], result["warnings"])
        self.assertFalse(os.path.exists(os.path.join(root, ".claude", "skills", "fx-skill",
                                                     "alias.md")))

    def test_a_linked_source_skill_folder_is_e_skill_link_and_writes_nothing(self):
        base, src, skills, root = self.prepared(compile_with=False)
        real_dir = os.path.join(base, "real-skill")
        shutil.move(os.path.join(skills, "fx-skill"), real_dir)
        self.make_link(os.path.join(skills, "fx-skill"), real_dir)
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-SKILL-LINK")
        self.assertEqual(tree(root), [])

    def test_crlf_and_mixed_skill_files_are_copied_byte_for_byte(self):
        mixed = b"a\r\nb\nc\r\r\nd\re\r\n"
        base, src, skills, root = self.prepared_with("mixed.md", mixed)
        write_bytes(os.path.join(skills, "fx-skill", "crlf.md"), b"x\r\ny\r\n")
        self.assertEqual(self.go(src, skills, root)[0], 0)
        for harness_dir in (".claude", ".agents"):
            folder = os.path.join(root, harness_dir, "skills", "fx-skill")
            self.assertEqual(read_bytes(os.path.join(folder, "mixed.md")), mixed)
            self.assertEqual(read_bytes(os.path.join(folder, "crlf.md")), b"x\r\ny\r\n")

    def test_the_journal_accepts_every_migration_form_of_a_file(self):
        data = b"line one\r\nline two\r\n"
        norm = hashlib.sha256(ac._norm(data)).hexdigest()
        for listed in (hashlib.sha256(data).hexdigest(),
                       hashlib.sha256(ac._norm(data).replace(b"\n", b"\r\n")).hexdigest(),
                       norm):
            forms = {"f.md": ac._sha_forms(data)}
            pending = {"out/f.md": [listed]}
            self.assertIsNone(ac.skill_overwrite_problem(
                {"f.md": norm}, {}, pending, "out/", forms), listed)

    def test_a_journal_hash_of_other_content_is_still_a_hand_edit(self):
        data = b"line one\r\n"
        norm = hashlib.sha256(ac._norm(data)).hexdigest()
        pending = {"out/f.md": [hashlib.sha256(b"something else\n").hexdigest()]}
        self.assertIsNotNone(ac.skill_overwrite_problem(
            {"f.md": norm}, {}, pending, "out/", {"f.md": ac._sha_forms(data)}))

    def test_a_hand_edit_against_a_raw_hash_report_is_refused(self):
        base, src, skills, root = self.prepared(crlf=True)
        self.raw_report(root)
        copy = os.path.join(root, ".claude", "skills", "fx-skill", "SKILL.md")
        with open(copy, "ab") as handle:
            handle.write(b"hand edit\r\n")
        code, result = self.go(src, skills, root)
        self.assertEqual(code, 1)
        self.assertError(result, "E-OUTPUT-FOREIGN")


for _inherited in [n for n in dir(TestLineEndingsAndReportLinks) if n.startswith("test_")]:
    if _inherited not in TestCycleTwoDefects.__dict__:
        setattr(TestCycleTwoDefects, _inherited, None)
del _inherited


if __name__ == "__main__":
    unittest.main()
