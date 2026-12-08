#!/usr/bin/env python3
"""Tests for scripts/engine_preflight.py (plan task t-2-2-4, design-toolchain.md 6.3).

Test ids follow design-toolchain.md section 6.3:

    TE-01 a version equal to the floor is ok
    TE-02 one patch below the floor: below-floor, the mechanism named
    TE-03 numeric comparison: 2.1.9 is below 2.1.10
    TE-04 an unparseable or empty version: unknown, exit 1
    TE-05 above the ceiling: a notice and exit 0; with --ceiling refuse: exit 1
    TE-06 each discovery source failing (binary missing, transcript absent, version
          resource unreadable): unknown
    TE-07 a four-part Antigravity version (2.19.1.0) is reduced to 2.19.1
    TE-08 --json output is ASCII and stable
    TE-09 below-documented-range has one definition: older than the lower bound of the
          documented range of the managed keys (the M-CC-006 row), which
          key_honoured_from can only raise

Review items of the correction pass (plan task t-2-3-2) have their own classes:

    Q11  with no --claude-bin every claude on PATH and at the known install locations
         is read, one row per binary, none picked; --claude-bin narrows to one binary
    Q12  the desktop row comes from the newest session line whose entrypoint is
         claude-desktop, a CLI line never counts, and CLAUDE_CONFIG_DIR is honoured
    Q13a the floors file is checked against version-floors.schema.json when it is
         loaded, and a schema failure is exit 2

Every reading is a fixture: a recorded '--version' output, a session JSONL, a version
resource string (tests/fixtures/preflight/). No test reads this machine's engines: the
discovery functions are replaced by fixture readings, or every source is named as a
path that does not exist, or the engines are stub scripts in a temporary folder that
print a recorded output, found through a PATH, a home and an APPDATA that the test
sets. The floors table of the tests is a fixture too, so a later change of the real
table cannot break them; one test only checks that the real table resolves.

Python 3.8+ standard library only.
"""

import calendar
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import engine_preflight as ep  # noqa: E402
import schema_lite  # noqa: E402

CLI = os.path.join(SCRIPTS_DIR, "engine_preflight.py")
FIXTURES = os.path.join(REPO_ROOT, "tests", "fixtures", "preflight")
FLOORS = os.path.join(FIXTURES, "version-floors.json")
SESSION = os.path.join(FIXTURES, "session.jsonl")
SESSION_CLI = os.path.join(FIXTURES, "session-cli.jsonl")
LIVE_FLOORS = os.path.join(SCRIPTS_DIR, "harness", "version-floors.json")
SCHEMA_FILE = os.path.join(SCRIPTS_DIR, "harness", "schemas", "version-floors.schema.json")

REAL = object()
ENGINE_ORDER = ["claude-code-cli", "claude-code-desktop", "antigravity-app", "agy"]
REPORT_KEYS = ["ceiling_policy", "engines", "exit_code", "floors_file", "notices",
               "passed", "schema", "warnings"]
CURRENT = "2.1.296 (Claude Code)\n"
STALE = "2.1.78 (Claude Code)\n"


def fixture_text(name):
    with open(os.path.join(FIXTURES, name), "rb") as handle:
        return handle.read().decode("ascii")


def write_bytes(path, data):
    with open(path, "wb") as handle:
        handle.write(data)


def reading(text):
    return ep.Reading(text, "fixture reading", "fixture", "", None)


def unreadable(reason):
    return ep.Reading(None, "fixture reading", "fixture", "", reason)


def spec_of(engine_id):
    return [item for item in ep.ENGINES if item.id == engine_id][0]


def set_at(data, keys, value):
    node = data
    for key in keys[:-1]:
        node = node[key]
    node[keys[-1]] = value


def drop_at(data, keys):
    node = data
    for key in keys[:-1]:
        node = node[key]
    del node[keys[-1]]


def jsonl_line(version, entrypoint, stamp):
    return ('{"type":"assistant","version":"%s","entrypoint":"%s","timestamp":"%s"}\n'
            % (version, entrypoint, stamp)).encode("ascii")


def set_time(path, stamp):
    moment = calendar.timegm(time.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ"))
    os.utime(path, (moment, moment))


@contextlib.contextmanager
def patched(cli=None, desktop=None, app=None, agy=None):
    """Replace the discovery functions: a Reading answers, None forbids, REAL keeps.

    For the CLI, a Reading or a list of them answers both the named-binary function and
    the enumerating one.
    """
    names = []
    if cli is None:
        names += [("discover_claude_cli", None), ("discover_claude_binaries", None)]
    elif cli is not REAL:
        readings = [cli] if isinstance(cli, ep.Reading) else list(cli)
        names += [("discover_claude_cli", readings[0]), ("discover_claude_binaries", readings)]
    names += [("discover_claude_desktop", desktop), ("discover_app", app), ("discover_agy", agy)]
    with contextlib.ExitStack() as stack:
        for name, value in names:
            if value is REAL:
                continue
            if value is None:
                patch = mock.patch.object(ep, name, side_effect=AssertionError(
                    "%s must not be called in this test" % name))
            else:
                patch = mock.patch.object(ep, name, return_value=value)
            stack.enter_context(patch)
        yield


def run_main(argv, **readings):
    out = io.StringIO()
    with patched(**readings), contextlib.redirect_stdout(out):
        code = ep.main(argv)
    return code, out.getvalue()


def at_floor():
    return dict(cli=reading("2.1.292 (Claude Code)\n"), desktop=reading("2.1.292"),
                app=reading("2.19.1.0\r\n"), agy=reading("1.2.14\n"))


def make_stub(directory, name, recorded, code=0):
    """A stub engine: a script that prints a recorded --version output and exits."""
    write_bytes(os.path.join(directory, name + "-output.txt"),
                fixture_text(recorded).encode("ascii"))
    if os.name == "nt":
        path = os.path.join(directory, name + ".cmd")
        body = '@echo off\r\ntype "%%~dp0%s-output.txt"\r\nexit /b %d\r\n' % (name, code)
    else:
        path = os.path.join(directory, name)
        body = '#!/bin/sh\ncat "$(dirname "$0")/%s-output.txt"\nexit %d\n' % (name, code)
    write_bytes(path, body.encode("ascii"))
    os.chmod(path, 0o755)
    return path


def touch_binary(folder):
    """An empty file that claude_candidates accepts as a runnable claude binary."""
    path = os.path.join(folder, "claude.cmd" if os.name == "nt" else "claude")
    write_bytes(path, b"stub")
    os.chmod(path, 0o755)
    return path


def fake_runner(code=0, out="", err="", raises=None):
    calls = []

    def runner(argv, timeout=None, env=None):
        calls.append((argv, env))
        if raises is not None:
            raise raises
        return code, out, err

    runner.calls = calls
    return runner


def runner_by_path(answers):
    """A runner that answers '<binary> --version' from {absolute path: text or (code, text)}."""
    calls = []

    def runner(argv, timeout=None, env=None):
        calls.append(list(argv))
        answer = answers[argv[0]]
        if isinstance(answer, tuple):
            return answer[0], answer[1], ""
        return 0, answer, ""

    runner.calls = calls
    return runner


REAL_RUN_COMMAND = ep.run_command


class PreflightCase(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.tmp = holder.name
        self.variants = 0
        guard = mock.patch.object(ep, "run_command", self.guarded_run)
        guard.start()
        self.addCleanup(guard.stop)

    def guarded_run(self, argv, timeout=ep.COMMAND_TIMEOUT, env=None):
        """The real runner, but only for a stub inside this test's temporary folder.

        A test that reaches any other program, such as an engine installed on this
        machine, fails here instead of reading it.
        """
        program = os.path.normcase(os.path.abspath(argv[0]))
        root = os.path.normcase(os.path.abspath(self.tmp)) + os.sep
        if not program.startswith(root):
            raise AssertionError("a test tried to run %s outside its temporary folder"
                                 % argv[0])
        return REAL_RUN_COMMAND(argv, timeout=timeout, env=env)

    def folder(self, *parts):
        path = os.path.join(self.tmp, *parts)
        os.makedirs(path, exist_ok=True)
        return path

    def table(self, mutate):
        """The floors fixture as a dict changed by mutate(data); nothing is written."""
        with open(FLOORS, "rb") as handle:
            data = json.loads(handle.read().decode("ascii"))
        mutate(data)
        return data

    def floors(self, mutate):
        """A copy of the floors fixture changed by mutate(data); returns its path."""
        data = self.table(mutate)
        self.variants += 1
        path = os.path.join(self.tmp, "floors-%d.json" % self.variants)
        write_bytes(path, json.dumps(data, indent=2, sort_keys=True).encode("ascii"))
        return path

    def check(self, extra=None, floors=FLOORS, **readings):
        code, text = run_main(["--json", "--floors", floors] + (extra or []), **readings)
        return code, json.loads(text)

    def run_quiet(self, argv, **readings):
        out = io.StringIO()
        err = io.StringIO()
        with patched(**readings), contextlib.redirect_stdout(out), \
                contextlib.redirect_stderr(err):
            code = ep.main(argv)
        return code, out.getvalue(), err.getvalue()

    def rows(self, report):
        return dict((row["engine"], row) for row in report["engines"])

    def verdicts(self, report):
        return [row["verdict"] for row in report["engines"]]


class TestTE01(PreflightCase):
    def test_te01_a_version_equal_to_the_floor_is_ok(self):
        code, report = self.check(**at_floor())
        self.assertEqual(code, 0)
        self.assertTrue(report["passed"])
        self.assertEqual([row["engine"] for row in report["engines"]], ENGINE_ORDER)
        self.assertEqual(self.verdicts(report), ["ok"] * 4)
        for row in report["engines"]:
            self.assertEqual(row["version"], row["floor"])
        self.assertEqual(report["notices"], [])

    def test_te01_the_recorded_readings_pass_and_are_above_the_reference(self):
        code, report = self.check(
            cli=reading(fixture_text("claude-version-output.txt")),
            desktop=ep.read_transcript(SESSION),
            app=reading(fixture_text("antigravity-productversion.txt")),
            agy=reading(fixture_text("agy-version-output.txt")))
        rows = self.rows(report)
        self.assertEqual(code, 0)
        self.assertEqual(rows["claude-code-cli"]["version"], "2.1.296")
        self.assertEqual(rows["claude-code-desktop"]["version"], "2.1.295")
        self.assertEqual(rows["antigravity-app"]["version"], "2.21.1")
        self.assertEqual(rows["agy"]["version"], "1.3.3")
        self.assertEqual(self.verdicts(report), ["ok"] * 4)
        self.assertEqual(len(report["notices"]), 4)


class TestTE02(PreflightCase):
    BELOW = dict(cli="2.1.291 (Claude Code)\n", desktop="2.1.291", app="2.19.0.0",
                 agy="1.2.13\n")
    SETTERS = {"claude-code-cli": ["M-CC-001", "M-CC-003"],
               "claude-code-desktop": ["M-CC-001", "M-CC-003"],
               "antigravity-app": ["M-AG-005"], "agy": ["M-AGY-003"]}

    def readings(self):
        return dict((key, reading(text)) for key, text in self.BELOW.items())

    def test_te02_one_patch_below_is_below_floor_and_names_the_mechanism(self):
        code, report = self.check(**self.readings())
        self.assertEqual(code, 1)
        self.assertFalse(report["passed"])
        self.assertEqual(self.verdicts(report), ["below-floor"] * 4)
        for row in report["engines"]:
            ids = self.SETTERS[row["engine"]]
            self.assertEqual([item["id"] for item in row["set_by"]], ids)
            self.assertTrue(all(item["mechanism"] for item in row["set_by"]))
            for ident in ids:
                self.assertIn(ident, row["reason"])

    def test_te02_the_text_report_names_the_mechanism(self):
        code, text = run_main(["--floors", FLOORS], **self.readings())
        self.assertEqual(code, 1)
        self.assertIn("[below-floor] agy", text)
        self.assertIn("M-AGY-003", text)
        self.assertIn("M-AG-005", text)
        self.assertIn("RESULT: FAIL", text)


class TestTE03(PreflightCase):
    def test_te03_versions_compare_numerically_not_as_text(self):
        self.assertLess(ep.parse_version("2.1.9")[0], ep.parse_version("2.1.10")[0])
        self.assertLess(ep.parse_version("1.9.0")[0], ep.parse_version("1.10.0")[0])

    def test_te03_the_verdict_follows_the_numeric_order(self):
        def raise_the_agy_floor(data):
            for surface in data["harnesses"]["agy"]["surfaces"].values():
                surface["engine_floor"] = "1.2.10"

        floors = self.floors(raise_the_agy_floor)
        cases = (("1.2.9", "below-floor"), ("1.2.10", "ok"), ("1.2.100", "ok"),
                 ("1.10.0", "ok"), ("1.1.99", "below-floor"))
        for text, verdict in cases:
            code, report = self.check(["--harness", "agy"], floors=floors, agy=reading(text))
            self.assertEqual(self.verdicts(report), [verdict], text)
            self.assertEqual(code, 0 if verdict == "ok" else 1, text)


class TestTE04(PreflightCase):
    UNUSABLE = ["", "   \r\n", "banana", "2.1", "2.1.x", "1.2.3.4.5", "2.1.296-beta.1",
                "v2.1.296-rc", "2.1.296 and 2.1.300"]

    def test_te04_an_unusable_reading_is_unknown_and_exit_1(self):
        for text in self.UNUSABLE:
            code, report = self.check(cli=reading(text), desktop=reading(text),
                                      app=reading(text), agy=reading(text))
            self.assertEqual(code, 1, repr(text))
            self.assertEqual(self.verdicts(report), ["unknown"] * 4, repr(text))
            for row in report["engines"]:
                self.assertIsNone(row["version"])
                self.assertTrue(row["reason"].startswith("unusable reading"), row["reason"])

    def test_te04_the_recorded_usage_text_is_not_a_version(self):
        code, report = self.check(["--harness", "agy"],
                                  agy=reading(fixture_text("agy-usage-output.txt")))
        self.assertEqual(code, 1)
        self.assertEqual(self.verdicts(report), ["unknown"])

    def test_te04_a_four_part_version_is_unusable_outside_antigravity(self):
        code, report = self.check(cli=reading("2.1.296.1"), desktop=reading("2.1.296.1"),
                                  app=reading("2.19.1.0"), agy=reading("1.2.14.0"))
        self.assertEqual(self.verdicts(report), ["unknown", "unknown", "ok", "ok"])
        self.assertEqual(code, 1)

    def test_te04_a_v_prefix_and_trailing_text_are_tolerated(self):
        self.assertEqual(ep.parse_version("v2.1.296")[0], (2, 1, 296))
        self.assertEqual(ep.parse_version("2.1.296 (Claude Code)\n")[0], (2, 1, 296))
        self.assertEqual(ep.parse_version("agy version 1.3.3.")[0], (1, 3, 3))


class TestTE05(PreflightCase):
    def ceiling_floors(self):
        def set_the_ceiling(data):
            data["harnesses"]["claude-code"]["verified_ceiling"] = {
                "version": "2.1.296", "observed_on": "2026-10-10"}

        return self.floors(set_the_ceiling)

    def readings(self):
        readings = at_floor()
        readings["cli"] = reading("2.1.300 (Claude Code)\n")
        readings["desktop"] = reading("2.1.296")
        return readings

    def test_te05_above_the_ceiling_is_a_notice_and_exit_0(self):
        floors = self.ceiling_floors()
        code, report = self.check(floors=floors, **self.readings())
        rows = self.rows(report)
        self.assertEqual(code, 0)
        self.assertTrue(report["passed"])
        self.assertEqual(rows["claude-code-cli"]["verdict"], "above-ceiling")
        self.assertEqual(rows["claude-code-cli"]["ceiling"], "2.1.296")
        self.assertEqual(rows["claude-code-desktop"]["verdict"], "ok")
        self.assertEqual(len(report["notices"]), 1)
        for word in ("2.1.300", "ceiling", "2026-10-10", "re-verification"):
            self.assertIn(word, report["notices"][0])
        text = run_main(["--floors", floors], **self.readings())[1]
        self.assertIn("NOTICES", text)
        self.assertIn("RESULT: PASS", text)

    def test_te05_ceiling_refuse_makes_it_exit_1(self):
        code, report = self.check(["--ceiling", "refuse"], floors=self.ceiling_floors(),
                                  **self.readings())
        self.assertEqual(code, 1)
        self.assertFalse(report["passed"])
        self.assertEqual(report["ceiling_policy"], "refuse")
        self.assertEqual(self.rows(report)["claude-code-cli"]["verdict"], "above-ceiling")

    def test_te05_a_null_ceiling_gives_a_notice_and_never_a_refusal(self):
        readings = at_floor()
        readings["cli"] = reading("2.1.300 (Claude Code)\n")
        code, report = self.check(**readings)
        self.assertEqual(code, 0)
        self.assertEqual(self.rows(report)["claude-code-cli"]["verdict"], "ok")
        self.assertEqual(len(report["notices"]), 1)
        self.assertIn("reference 2.1.292", report["notices"][0])
        self.assertIn("no verified ceiling", report["notices"][0])
        code, report = self.check(["--ceiling", "refuse"], **readings)
        self.assertEqual(code, 0)
        self.assertTrue(any("no effect" in item for item in report["warnings"]))


class TestTE06(PreflightCase):
    def setUp(self):
        super(TestTE06, self).setUp()
        self.binary = os.path.join(self.tmp, "engine-binary")
        write_bytes(self.binary, b"not a real engine")
        self.missing = os.path.join(self.tmp, "does-not-exist")
        self.data = ep.load_floors(FLOORS)

    def assert_unknown(self, engine_id, found):
        row, _, _ = ep.build_row(spec_of(engine_id), found, self.data, "notice")
        self.assertEqual(row["verdict"], "unknown", found)
        self.assertTrue(row["reason"].startswith("discovery failed"), row["reason"])
        self.assertIsNotNone(row["floor"])
        return row

    def test_te06_a_missing_binary_is_unknown(self):
        found = ep.discover_claude_cli(self.missing)
        self.assertIn("binary not found", found.error)
        self.assert_unknown("claude-code-cli", found)
        found = ep.discover_agy(self.missing)
        self.assertIn("binary not found", found.error)
        self.assert_unknown("agy", found)

    def test_te06_no_binary_found_anywhere_is_unknown_and_nothing_is_run(self):
        runner = fake_runner(out=CURRENT)
        found = ep.discover_claude_binaries(path_env=self.folder("empty"),
                                            home=self.folder("nohome"),
                                            appdata=self.folder("noappdata"), runner=runner)
        self.assertEqual(runner.calls, [])
        self.assertEqual(len(found), 1)
        self.assertIn("--claude-bin", found[0].error)
        self.assert_unknown("claude-code-cli", found[0])
        self.assertIsNotNone(ep.discover_claude_cli(None).error)

    def test_te06_a_binary_that_fails_or_prints_nothing_is_unknown(self):
        cases = (fake_runner(code=2, out="2.1.296\n"), fake_runner(),
                 fake_runner(raises=OSError("blocked")),
                 fake_runner(raises=subprocess.TimeoutExpired("engine", 1)))
        for runner in cases:
            found = ep.discover_claude_cli(self.binary, runner=runner)
            self.assertIsNotNone(found.error)
            self.assert_unknown("claude-code-cli", found)
        found = ep.discover_agy(self.binary, runner=fake_runner(
            code=2, out=fixture_text("agy-usage-output.txt")))
        self.assertIn("exited with code 2", found.error)
        self.assert_unknown("agy", found)

    def test_te06_the_binary_is_run_by_its_absolute_path(self):
        runner = fake_runner(out=CURRENT)
        found = ep.discover_claude_cli(self.binary, runner=runner)
        self.assertIsNone(found.error)
        self.assertEqual(runner.calls[0][0], [os.path.abspath(self.binary), "--version"])

    def test_te06_an_absent_or_unusable_transcript_is_unknown(self):
        empty = os.path.join(self.tmp, "empty.jsonl")
        write_bytes(empty, b"")
        no_version = os.path.join(self.tmp, "no-version.jsonl")
        write_bytes(no_version, b'{"type":"summary"}\nnot json at all\n')
        no_projects = self.folder("projects")
        cases = (ep.discover_claude_desktop(self.missing, None),
                 ep.discover_claude_desktop(empty, None),
                 ep.discover_claude_desktop(no_version, None),
                 ep.discover_claude_desktop(SESSION_CLI, None),
                 ep.discover_claude_desktop(self.tmp, None),
                 ep.discover_claude_desktop(None, no_projects),
                 ep.discover_claude_desktop(None, self.missing))
        for found in cases:
            self.assertIsNotNone(found.error)
            self.assert_unknown("claude-code-desktop", found)

    def test_te06_an_unreadable_version_resource_is_unknown(self):
        with mock.patch.object(ep, "powershell_path", return_value="powershell-stub"):
            cases = (ep.read_product_version(self.missing, runner=fake_runner()),
                     ep.read_product_version(self.binary, runner=fake_runner()),
                     ep.read_product_version(self.binary, runner=fake_runner(code=1)),
                     ep.read_product_version(self.binary,
                                             runner=fake_runner(raises=OSError("blocked"))),
                     ep.read_product_version(None, runner=fake_runner()))
        with mock.patch.object(ep, "powershell_path", return_value=None):
            cases += (ep.read_product_version(self.binary, runner=fake_runner()),)
        for found in cases:
            self.assertIsNotNone(found.error)
            self.assert_unknown("antigravity-app", found)

    def test_te06_the_version_resource_is_read_through_one_powershell_call(self):
        runner = fake_runner(out="2.19.1.0\r\n")
        with mock.patch.object(ep, "powershell_path", return_value="powershell-stub"):
            found = ep.read_product_version(self.binary, runner=runner)
        argv, env = runner.calls[0]
        self.assertIsNone(found.error)
        self.assertEqual(found.text.strip(), "2.19.1.0")
        self.assertEqual(env[ep.PATH_VARIABLE], os.path.abspath(self.binary))
        self.assertIn("ProductVersion", argv[-1])
        self.assertIn(ep.PATH_VARIABLE, argv[-1])

    def test_te06_every_source_failing_through_the_cli_is_unknown_with_exit_1(self):
        argv = ["--json", "--floors", FLOORS, "--claude-bin", self.missing,
                "--transcript", self.missing, "--app-exe", self.missing,
                "--agy-bin", self.missing]
        out = io.StringIO()
        with patched(cli=REAL, desktop=REAL, app=REAL, agy=REAL), \
                contextlib.redirect_stdout(out):
            code = ep.main(argv)
        report = json.loads(out.getvalue())
        self.assertEqual(code, 1)
        self.assertEqual(self.verdicts(report), ["unknown"] * 4)
        for row in report["engines"]:
            self.assertIsNotNone(row["floor"])


class TestTE07(PreflightCase):
    def test_te07_a_four_part_antigravity_version_is_reduced_to_three(self):
        self.assertEqual(ep.parse_version("2.19.1.0", reduce=True), ((2, 19, 1), None))
        code, report = self.check(["--harness", "antigravity-app"], app=reading("2.19.1.0"))
        row = report["engines"][0]
        self.assertEqual((code, row["version"], row["verdict"]), (0, "2.19.1", "ok"))

    def test_te07_the_reduced_version_is_the_one_compared(self):
        for text, version, verdict in (("2.19.0.0", "2.19.0", "below-floor"),
                                       ("2.19.1.7", "2.19.1", "ok")):
            code, report = self.check(["--harness", "antigravity-app"], app=reading(text))
            row = report["engines"][0]
            self.assertEqual((row["version"], row["verdict"]), (version, verdict), text)

    def test_te07_the_recorded_product_version_is_reduced(self):
        code, report = self.check(
            ["--harness", "antigravity-app"],
            app=reading(fixture_text("antigravity-productversion.txt")))
        self.assertEqual(report["engines"][0]["version"], "2.21.1")
        self.assertEqual(code, 0)

    def test_te07_a_claude_code_version_is_never_reduced(self):
        self.assertEqual(ep.parse_version("2.1.296.1")[0], None)
        self.assertIn("four-part", ep.parse_version("2.1.296.1")[1])


class TestTE08(PreflightCase):
    def readings(self):
        readings = at_floor()
        readings["cli"] = reading("2.1.296 (Claude Code) caf" + chr(0xe9) + " " + chr(0x4e2d)
                                  + "\n")
        return readings

    def test_te08_json_output_is_ascii_and_stable(self):
        argv = ["--json", "--floors", FLOORS]
        first_code, first = run_main(argv, **self.readings())
        second_code, second = run_main(argv, **self.readings())
        self.assertEqual((first_code, first), (second_code, second))
        first.encode("ascii")
        report = json.loads(first)
        self.assertEqual(sorted(report), REPORT_KEYS)
        self.assertEqual(report["schema"], "engine-preflight/1")
        self.assertEqual(first, json.dumps(report, indent=2, sort_keys=True,
                                           ensure_ascii=True) + "\n")
        self.assertIn("\\u00e9", first)

    def test_te08_text_output_is_ascii_and_stable(self):
        first = run_main(["--floors", FLOORS], **self.readings())
        second = run_main(["--floors", FLOORS], **self.readings())
        self.assertEqual(first, second)
        first[1].encode("ascii")
        self.assertIn("\\xe9", first[1])


class TestEndToEnd(PreflightCase):
    """Real processes: stub engines that print recorded outputs, and the real runner."""

    def run_cli(self, args):
        proc = subprocess.run([sys.executable, CLI] + args, stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120,
                              env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
        return proc.returncode, proc.stdout, proc.stderr

    def test_te08_a_real_run_with_stubs_is_stable_and_ascii(self):
        claude = make_stub(self.tmp, "claude", "claude-version-output.txt")
        argv = ["--json", "--floors", FLOORS, "--harness", "claude-code",
                "--claude-bin", claude, "--transcript", SESSION]
        first = self.run_cli(argv)
        second = self.run_cli(argv)
        self.assertEqual(first, second)
        code, out, err = first
        self.assertEqual((code, err), (0, b""))
        report = json.loads(out.decode("ascii"))
        rows = self.rows(report)
        self.assertEqual(rows["claude-code-cli"]["version"], "2.1.296")
        self.assertEqual(rows["claude-code-desktop"]["version"], "2.1.295")
        self.assertEqual(self.verdicts(report), ["ok", "ok"])

    def test_the_agy_stub_prints_the_recorded_version(self):
        agy = make_stub(self.tmp, "agy", "agy-version-output.txt")
        code, out, err = self.run_cli(["--json", "--floors", FLOORS, "--harness", "agy",
                                       "--agy-bin", agy])
        report = json.loads(out.decode("ascii"))
        self.assertEqual((code, err), (0, b""))
        self.assertEqual(report["engines"][0]["version"], "1.3.3")

    def test_te06_a_stub_that_fails_is_not_trusted(self):
        agy = make_stub(self.tmp, "agy", "agy-usage-output.txt", code=2)
        code, out, err = self.run_cli(["--json", "--floors", FLOORS, "--harness", "agy",
                                       "--agy-bin", agy])
        row = json.loads(out.decode("ascii"))["engines"][0]
        self.assertEqual(code, 1)
        self.assertEqual(row["verdict"], "unknown")
        self.assertIn("exited with code 2", row["reason"])

    def test_help_is_ascii_and_exits_0(self):
        code, out, err = self.run_cli(["--help"])
        self.assertEqual(code, 0)
        out.decode("ascii")
        for word in (b"--claude-bin", b"--agy-bin", b"--floors", b"--ceiling", b"--json"):
            self.assertIn(word, out)


class TestTE09(PreflightCase):
    def with_key(self, value):
        def set_the_key(data):
            data["harnesses"]["claude-code"]["key_honoured_from"] = value

        return self.floors(set_the_key)

    def judge(self, text, floors=FLOORS):
        code, report = self.check(["--harness", "claude-code"], floors=floors,
                                  cli=reading(text), desktop=reading(text))
        rows = self.rows(report)
        self.assertEqual(rows["claude-code-cli"]["verdict"],
                         rows["claude-code-desktop"]["verdict"], text)
        return code, rows["claude-code-cli"]

    def test_te09_without_key_honoured_from_the_documented_range_defines_the_verdict(self):
        for text in ("2.1.78 (Claude Code)", "2.1.278 (Claude Code)", "2.1.282"):
            code, row = self.judge(text)
            self.assertEqual((code, row["verdict"]), (1, "below-documented-range"), text)
            self.assertEqual(row["range_lower_bound"], "2.1.283")
            self.assertIn("M-CC-006", row["reason"])
            self.assertIn("PC-03", row["reason"])
        for text in ("2.1.283", "2.1.288", "2.1.291"):
            code, row = self.judge(text)
            self.assertEqual((code, row["verdict"]), (1, "below-floor"), text)
        self.assertEqual(self.judge("2.1.292"), (0, mock.ANY))
        self.assertEqual(self.judge("2.1.292")[1]["verdict"], "ok")

    def test_te09_a_reading_below_key_honoured_from_is_below_documented_range(self):
        floors = self.with_key("2.1.290")
        for text in ("2.1.288", "2.1.289"):
            code, row = self.judge(text, floors)
            self.assertEqual((code, row["verdict"]), (1, "below-documented-range"), text)
            self.assertEqual(row["range_lower_bound"], "2.1.290")
            self.assertIn("key_honoured_from", row["reason"])
        self.assertEqual(self.judge("2.1.290", floors)[1]["verdict"], "below-floor")
        self.assertEqual(self.judge("2.1.292", floors)[1]["verdict"], "ok")

    def test_te09_key_honoured_from_can_only_tighten_the_definition(self):
        floors = self.with_key("2.1.280")
        code, row = self.judge("2.1.282", floors)
        self.assertEqual(row["verdict"], "below-documented-range")
        self.assertEqual(row["range_lower_bound"], "2.1.283")
        self.assertEqual(self.judge("2.1.283", floors)[1]["verdict"], "below-floor")

    def test_te09_the_definition_needs_its_row_in_the_floors_file(self):
        def drop_the_row(data):
            section = data["harnesses"]["claude-code"]
            section["mechanisms"] = [item for item in section["mechanisms"]
                                     if item["id"] != "M-CC-006"]

        def blank_the_bound(data):
            for item in data["harnesses"]["claude-code"]["mechanisms"]:
                if item["id"] == "M-CC-006":
                    item["min_version"] = None

        for floors in (self.floors(drop_the_row), self.floors(blank_the_bound)):
            code, row = self.judge("2.1.296", floors)
            self.assertEqual((code, row["verdict"]), (1, "unknown"))
            self.assertIn("documented range", row["reason"])

    def test_te09_a_malformed_key_honoured_from_cannot_reach_a_verdict_as_ok(self):
        data = self.table(lambda d: set_at(
            d, ["harnesses", "claude-code", "key_honoured_from"], "banana"))
        row, _, _ = ep.build_row(spec_of("claude-code-cli"), reading("2.1.296"), data, "notice")
        self.assertEqual(row["verdict"], "unknown")
        self.assertIn("documented range", row["reason"])

    def test_te09_the_other_harnesses_never_get_the_verdict(self):
        code, report = self.check(app=reading("1.0.0.0"), agy=reading("0.0.1"),
                                  cli=reading("2.1.296"), desktop=reading("2.1.296"))
        self.assertEqual(self.verdicts(report), ["ok", "ok", "below-floor", "below-floor"])
        for row in report["engines"][2:]:
            self.assertIsNone(row["range_lower_bound"])

    def test_te09_the_verdict_vocabulary_is_closed(self):
        self.assertEqual(ep.VERDICTS, ("ok", "below-floor", "below-documented-range",
                                       "unknown", "above-ceiling"))
        self.assertNotIn("predates-key", ep.VERDICTS)
        self.assertEqual(ep.FAILING, ("below-floor", "below-documented-range", "unknown"))


class TestQ11(PreflightCase):
    """With no --claude-bin: every claude binary found, one row each, none picked."""

    def setUp(self):
        super(TestQ11, self).setUp()
        self.home = os.path.join(self.tmp, "home")
        self.appdata = os.path.join(self.tmp, "appdata")
        self.first = touch_binary(self.folder("first"))
        self.npm = touch_binary(self.folder("appdata", "npm"))
        self.stale = touch_binary(self.folder("home", ".local", "bin"))
        self.path_dirs = [os.path.dirname(self.first), os.path.dirname(self.npm)]

    def answers(self, stale=STALE):
        return {os.path.abspath(self.first): CURRENT, os.path.abspath(self.npm): CURRENT,
                os.path.abspath(self.stale): stale}

    def run_claude(self, answers, extra=None, path_dirs=None, home=None, appdata=None):
        home = home or self.home
        env = {"PATH": os.pathsep.join(self.path_dirs if path_dirs is None else path_dirs),
               "APPDATA": appdata or self.appdata, "USERPROFILE": home, "HOME": home}
        runner = runner_by_path(answers)
        out = io.StringIO()
        with mock.patch.dict(os.environ, env), mock.patch.object(ep, "run_command", runner), \
                patched(cli=REAL, desktop=reading("2.1.295")), contextlib.redirect_stdout(out):
            code = ep.main(["--json", "--floors", FLOORS, "--harness", "claude-code"]
                           + (extra or []))
        return code, json.loads(out.getvalue()), runner

    def cli_rows(self, report):
        return [row for row in report["engines"] if row["engine"] == "claude-code-cli"]

    def test_every_binary_is_listed_once_in_path_then_known_location_order(self):
        plain = self.folder("plain")
        write_bytes(os.path.join(plain, "claude"), b"not runnable")
        if os.name != "nt":
            os.chmod(os.path.join(plain, "claude"), 0o644)
        first_dir = os.path.dirname(self.first)
        path_env = os.pathsep.join(['"%s"' % first_dir, os.path.dirname(self.npm), first_dir,
                                    "relative-folder", "", plain])
        found = ep.claude_candidates(path_env, self.home, self.appdata)
        self.assertEqual(found, [self.first, self.npm, self.stale])

    def test_a_relative_path_entry_is_never_searched(self):
        touch_binary(self.folder("cwd", "relative"))
        old = os.getcwd()
        os.chdir(os.path.join(self.tmp, "cwd"))
        self.addCleanup(os.chdir, old)
        self.assertEqual(ep.claude_candidates("relative" + os.pathsep + ".",
                                              self.folder("nohome"), None), [])

    def test_one_row_per_binary_and_a_stale_one_fails_the_run(self):
        code, report, runner = self.run_claude(self.answers())
        rows = self.cli_rows(report)
        self.assertEqual([row["reading"]["source"] for row in rows],
                         [self.first, self.npm, self.stale])
        self.assertEqual([row["version"] for row in rows], ["2.1.296", "2.1.296", "2.1.78"])
        self.assertEqual([row["verdict"] for row in rows],
                         ["ok", "ok", "below-documented-range"])
        self.assertEqual(code, 1)
        self.assertFalse(report["passed"])
        self.assertEqual(sorted(call[0] for call in runner.calls),
                         sorted(os.path.abspath(path) for path in self.answers()))

    def test_a_binary_below_the_floor_but_inside_the_documented_range_fails_too(self):
        code, report, _ = self.run_claude(self.answers("2.1.288 (Claude Code)\n"))
        self.assertEqual([row["verdict"] for row in self.cli_rows(report)],
                         ["ok", "ok", "below-floor"])
        self.assertEqual(code, 1)

    def test_known_install_locations_are_read_even_when_not_on_path(self):
        code, report, runner = self.run_claude(self.answers(),
                                               path_dirs=[os.path.dirname(self.first)])
        rows = self.cli_rows(report)
        self.assertEqual([row["reading"]["source"] for row in rows],
                         [self.first, self.stale, self.npm])
        self.assertEqual([row["verdict"] for row in rows],
                         ["ok", "below-documented-range", "ok"])
        self.assertEqual(code, 1)

    def test_all_current_binaries_pass(self):
        code, report, _ = self.run_claude(self.answers(CURRENT))
        self.assertEqual(len(self.cli_rows(report)), 3)
        self.assertEqual(self.verdicts(report), ["ok"] * 4)
        self.assertEqual(code, 0)

    def test_claude_bin_narrows_the_check_to_one_binary(self):
        code, report, runner = self.run_claude(self.answers(), extra=["--claude-bin", self.first])
        rows = self.cli_rows(report)
        self.assertEqual([row["reading"]["source"] for row in rows], [self.first])
        self.assertEqual(code, 0)
        self.assertEqual(runner.calls, [[os.path.abspath(self.first), "--version"]])

    def test_no_binary_found_is_one_unknown_row_with_a_hint(self):
        code, report, runner = self.run_claude({}, path_dirs=[self.folder("empty")],
                                               home=self.folder("emptyhome"),
                                               appdata=self.folder("emptyappdata"))
        rows = self.cli_rows(report)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["verdict"], "unknown")
        self.assertIn("--claude-bin", rows[0]["reason"])
        self.assertEqual((code, runner.calls), (1, []))

    def test_a_binary_that_cannot_be_read_does_not_hide_the_others(self):
        answers = self.answers(CURRENT)
        answers[os.path.abspath(self.npm)] = (2, "")
        code, report, _ = self.run_claude(answers)
        self.assertEqual([row["verdict"] for row in self.cli_rows(report)],
                         ["ok", "unknown", "ok"])
        self.assertEqual(code, 1)

    def test_the_text_report_shows_each_binary_path_and_version(self):
        out = io.StringIO()
        env = {"PATH": os.pathsep.join(self.path_dirs), "APPDATA": self.appdata,
               "USERPROFILE": self.home, "HOME": self.home}
        with mock.patch.dict(os.environ, env), \
                mock.patch.object(ep, "run_command", runner_by_path(self.answers())), \
                patched(cli=REAL, desktop=reading("2.1.295")), contextlib.redirect_stdout(out):
            ep.main(["--floors", FLOORS, "--harness", "claude-code"])
        text = out.getvalue()
        self.assertIn("[ok] claude-code-cli (Claude Code CLI) %s" % self.first, text)
        self.assertIn("[below-documented-range] claude-code-cli (Claude Code CLI) %s"
                      % self.stale, text)
        self.assertIn("RESULT: FAIL", text)

    def test_stub_binaries_through_the_real_runner_are_all_read(self):
        current = make_stub(self.folder("real", "current"), "claude", "claude-version-output.txt")
        stale = make_stub(self.folder("real", "home", ".local", "bin"), "claude",
                          "claude-version-stale-output.txt")
        found = ep.discover_claude_binaries(
            path_env=os.path.dirname(current), home=os.path.join(self.tmp, "real", "home"),
            appdata=self.folder("real", "appdata"))
        self.assertEqual([item.source for item in found], [current, stale])
        self.assertEqual([ep.parse_version(item.text)[0] for item in found],
                         [(2, 1, 296), (2, 1, 78)])


class TestQ12(PreflightCase):
    """The desktop row: the newest line whose entrypoint is claude-desktop."""

    def session(self, project, name, lines, stamp, root="projects"):
        path = os.path.join(self.folder(root, project), name)
        write_bytes(path, b"".join(lines))
        set_time(path, stamp)
        return path

    def projects(self):
        return os.path.join(self.tmp, "projects")

    def test_a_cli_only_session_has_no_desktop_line(self):
        found = ep.read_transcript(SESSION_CLI)
        self.assertIsNone(found.text)
        self.assertIn("entrypoint claude-desktop", found.error)
        code, report = self.check(["--harness", "claude-code", "--transcript", SESSION_CLI],
                                  cli=reading("2.1.296"), desktop=REAL)
        row = self.rows(report)["claude-code-desktop"]
        self.assertEqual((code, row["verdict"], row["version"]), (1, "unknown", None))

    def test_a_newer_cli_line_in_the_same_file_never_counts(self):
        path = os.path.join(self.tmp, "mixed.jsonl")
        write_bytes(path, jsonl_line("2.1.294", "claude-desktop", "2026-10-10T04:00:00.000Z")
                    + jsonl_line("2.1.295", "claude-desktop", "2026-10-10T05:00:00.000Z")
                    + jsonl_line("2.1.296", "cli", "2026-10-10T06:00:00.000Z")
                    + jsonl_line("2.1.297", "sdk-cli", "2026-10-10T07:00:00.000Z"))
        found = ep.read_transcript(path)
        self.assertEqual((found.text, found.error), ("2.1.295", None))

    def test_default_discovery_skips_cli_files_and_uses_the_desktop_line(self):
        self.session("p1", "cli.jsonl", [jsonl_line("2.1.296", "cli", "2026-10-10T07:00:00.000Z")],
                     "2026-10-10T07:00:00Z")
        desk = self.session("p2", "desk.jsonl",
                            [jsonl_line("2.1.295", "claude-desktop", "2026-10-10T06:00:00.000Z")],
                            "2026-10-10T06:00:00Z")
        found = ep.discover_claude_desktop(None, self.projects())
        self.assertEqual((found.text, found.source, found.error), ("2.1.295", desk, None))

    def test_only_cli_files_is_unknown(self):
        self.session("p1", "a.jsonl", [jsonl_line("2.1.296", "cli", "2026-10-10T07:00:00.000Z")],
                     "2026-10-10T07:00:00Z")
        self.session("p2", "b.jsonl", [jsonl_line("2.1.296", "sdk-cli", "2026-10-10T06:00:00.000Z")],
                     "2026-10-10T06:00:00Z")
        found = ep.discover_claude_desktop(None, self.projects())
        self.assertIsNone(found.text)
        self.assertIn("no line with entrypoint claude-desktop", found.error)

    def test_the_newest_line_time_wins_across_files(self):
        self.session("p1", "later-write.jsonl",
                     [jsonl_line("2.1.290", "claude-desktop", "2026-10-10T04:00:00.000Z")],
                     "2026-10-10T05:30:00Z")
        newer = self.session("p2", "newer-line.jsonl",
                             [jsonl_line("2.1.295", "claude-desktop", "2026-10-10T05:00:00.000Z")],
                             "2026-10-10T05:00:00Z")
        found = ep.discover_claude_desktop(None, self.projects())
        self.assertEqual((found.text, found.source), ("2.1.295", newer))

    def test_a_file_older_than_the_best_line_is_not_scanned(self):
        self.session("p1", "new.jsonl",
                     [jsonl_line("2.1.295", "claude-desktop", "2026-10-10T06:00:00.000Z")],
                     "2026-10-10T06:00:00Z")
        self.session("p2", "old.jsonl",
                     [jsonl_line("2.1.280", "claude-desktop", "2026-10-10T04:00:00.000Z")],
                     "2026-10-10T04:00:00Z")
        with mock.patch.object(ep, "_scan_tail", wraps=ep._scan_tail) as spy:
            found = ep.discover_claude_desktop(None, self.projects())
        self.assertEqual(found.text, "2.1.295")
        self.assertEqual(spy.call_count, 1)

    def test_the_number_of_files_scanned_is_bounded(self):
        for index in range(4):
            self.session("p1", "cli%d.jsonl" % index,
                         [jsonl_line("2.1.296", "cli", "2026-10-10T07:0%d:00.000Z" % index)],
                         "2026-10-10T07:0%d:00Z" % index)
        self.session("p2", "desk.jsonl",
                     [jsonl_line("2.1.295", "claude-desktop", "2026-10-10T05:00:00.000Z")],
                     "2026-10-10T05:00:00Z")
        with mock.patch.object(ep, "SCAN_FILES", 3):
            found = ep.discover_claude_desktop(None, self.projects())
        self.assertIsNone(found.text)
        self.assertIn("newest 3 session files", found.error)

    def test_claude_config_dir_is_honoured_when_it_is_set(self):
        config = self.folder("config")
        default = os.path.join(os.path.expanduser("~"), ".claude", "projects")
        self.assertEqual(ep.default_projects_dir({"CLAUDE_CONFIG_DIR": config}),
                         os.path.join(config, "projects"))
        self.assertEqual(ep.default_projects_dir({}), default)
        self.assertEqual(ep.default_projects_dir({"CLAUDE_CONFIG_DIR": ""}), default)

    def test_claude_config_dir_drives_the_default_search_end_to_end(self):
        self.session("p1", "desk.jsonl",
                     [jsonl_line("2.1.295", "claude-desktop", "2026-10-10T06:00:00.000Z")],
                     "2026-10-10T06:00:00Z", root=os.path.join("config", "projects"))
        out = io.StringIO()
        with mock.patch.dict(os.environ, {"CLAUDE_CONFIG_DIR": os.path.join(self.tmp, "config")}), \
                patched(cli=reading("2.1.296"), desktop=REAL), contextlib.redirect_stdout(out):
            code = ep.main(["--json", "--floors", FLOORS, "--harness", "claude-code"])
        report = json.loads(out.getvalue())
        row = self.rows(report)["claude-code-desktop"]
        self.assertEqual((code, row["version"], row["verdict"]), (0, "2.1.295", "ok"))


class TestQ13a(PreflightCase):
    """The floors file is checked against version-floors.schema.json when it is loaded."""

    FLOOR = ["harnesses", "agy", "surfaces", "tui", "engine_floor"]
    CASES = (
        ("a null engine_floor", lambda d: set_at(d, TestQ13a.FLOOR, None), "engine_floor"),
        ("a floor that is not x.y.z", lambda d: set_at(d, TestQ13a.FLOOR, "1.2"), "engine_floor"),
        ("a missing harness section", lambda d: drop_at(d, ["harnesses", "agy"]), "agy"),
        ("a malformed key_honoured_from",
         lambda d: set_at(d, ["harnesses", "claude-code", "key_honoured_from"], "banana"),
         "key_honoured_from"),
        ("a mechanism key typo",
         lambda d: set_at(d, ["harnesses", "agy", "mechanisms", 0, "min_versoin"], "1.0.0"),
         "min_versoin"),
        ("a malformed ceiling",
         lambda d: set_at(d, ["harnesses", "agy", "verified_ceiling"],
                          {"version": "latest", "observed_on": None}), "verified_ceiling"),
        ("an unexpected top-level key", lambda d: set_at(d, ["extra"], 1), "extra"),
        ("a wrong schema id", lambda d: set_at(d, ["schema"], "version-floors/2"), "schema"),
    )

    def test_the_schema_is_inside_rs1_and_sits_with_the_other_schemas(self):
        schema = schema_lite.load_file(SCHEMA_FILE)
        self.assertEqual(schema_lite.schema_problems(schema), [])
        self.assertEqual(os.path.abspath(ep.FLOORS_SCHEMA_FILE), os.path.abspath(SCHEMA_FILE))

    def test_the_real_table_and_the_fixture_match_the_schema(self):
        schema = schema_lite.load_file(SCHEMA_FILE)
        for path in (LIVE_FLOORS, FLOORS):
            self.assertEqual(schema_lite.validate(schema_lite.load_file(path), schema), [], path)
            self.assertIsInstance(ep.load_floors(path), dict)

    def test_a_schema_failure_is_exit_2_with_the_path_and_no_engine_read(self):
        for label, mutate, fragment in self.CASES:
            code, out, err = self.run_quiet(["--json", "--floors", self.floors(mutate)])
            self.assertEqual((code, out), (2, ""), label)
            self.assertIn("version-floors.schema.json", err, label)
            self.assertIn(fragment, err, label)

    def test_the_schema_allows_the_optional_wsl2_surface(self):
        def add_wsl2(data):
            set_at(data, ["harnesses", "claude-code", "surfaces", "cli-wsl2"],
                   {"engine_floor": "2.1.292", "set_by": ["M-CC-001"]})

        code, report = self.check(floors=self.floors(add_wsl2), **at_floor())
        self.assertEqual(code, 0)

    def test_a_missing_schema_file_is_exit_2(self):
        with mock.patch.object(ep, "FLOORS_SCHEMA_FILE", os.path.join(self.tmp, "absent.json")):
            code, out, err = self.run_quiet(["--json", "--floors", FLOORS])
        self.assertEqual((code, out), (2, ""))
        self.assertIn("cannot load the floors schema", err)

    def test_a_schema_outside_rs1_is_exit_2(self):
        loose = os.path.join(self.tmp, "loose.schema.json")
        write_bytes(loose, b'{"oneOf": [{"type": "object"}]}')
        with mock.patch.object(ep, "FLOORS_SCHEMA_FILE", loose):
            code, out, err = self.run_quiet(["--json", "--floors", FLOORS])
        self.assertEqual((code, out), (2, ""))
        self.assertIn("outside the subset RS-1", err)


class TestTableProblems(PreflightCase):
    """A table that reaches the verdict without the schema check still never gives ok."""

    def row(self, engine_id, text, mutate):
        data = self.table(mutate)
        return ep.build_row(spec_of(engine_id), reading(text), data, "notice")

    def test_a_missing_harness_section_is_unknown(self):
        row, _, _ = self.row("agy", "1.3.3", lambda d: drop_at(d, ["harnesses", "agy"]))
        self.assertEqual(row["verdict"], "unknown")
        self.assertIn("no section for agy", row["reason"])

    def test_a_surface_without_a_floor_is_unknown_and_the_reading_is_kept(self):
        row, _, _ = self.row("antigravity-app", "2.21.1.0", lambda d: set_at(
            d, ["harnesses", "antigravity-app", "surfaces", "app", "engine_floor"], None))
        self.assertEqual((row["verdict"], row["version"]), ("unknown", "2.21.1"))
        self.assertIn("no usable floor", row["reason"])

    def test_a_malformed_ceiling_is_unknown(self):
        row, _, _ = self.row("agy", "1.3.3", lambda d: set_at(
            d, ["harnesses", "agy", "verified_ceiling"], {"version": "latest"}))
        self.assertEqual(row["verdict"], "unknown")
        self.assertIn("unusable ceiling", row["reason"])

    def test_a_malformed_reference_is_a_warning_and_the_verdict_stands(self):
        row, _, warnings = self.row("agy", "1.3.3", lambda d: set_at(
            d, ["harnesses", "agy", "reference"], {"version": "soon", "date": "2026-09-30"}))
        self.assertEqual(row["verdict"], "ok")
        self.assertTrue(any("reference" in item for item in warnings))

    def test_the_floor_of_agy_is_the_highest_of_its_surfaces(self):
        def raise_the_headless_floor(data):
            surface = data["harnesses"]["agy"]["surfaces"]["headless"]
            surface["engine_floor"] = "1.2.20"
            surface["set_by"] = ["M-AGY-009"]

        floors = self.floors(raise_the_headless_floor)
        code, report = self.check(["--harness", "agy"], floors=floors, agy=reading("1.2.15"))
        row = report["engines"][0]
        self.assertEqual((code, row["verdict"], row["floor"]), (1, "below-floor", "1.2.20"))
        self.assertEqual([item["id"] for item in row["set_by"]], ["M-AGY-009"])
        self.assertIsNone(row["set_by"][0]["mechanism"])

    def test_the_real_floors_table_resolves_for_every_engine(self):
        data = ep.load_floors(LIVE_FLOORS)
        for spec in ep.ENGINES:
            facts = ep.table_facts(spec, data)
            self.assertIsNone(facts["problem"], spec.id)
            self.assertIsNotNone(facts["floor"], spec.id)
            self.assertTrue(facts["set_by"], spec.id)
        facts = ep.table_facts(spec_of("claude-code-cli"), data)
        self.assertIsNotNone(facts["bound"])


class TestUsage(PreflightCase):
    def test_an_unknown_harness_is_a_usage_error(self):
        with self.assertRaises(SystemExit) as caught, \
                contextlib.redirect_stderr(io.StringIO()):
            ep.main(["--harness", "nope"])
        self.assertEqual(caught.exception.code, 2)

    def test_an_unusable_floors_file_is_exit_2_with_no_report(self):
        garbage = os.path.join(self.tmp, "garbage.json")
        write_bytes(garbage, b"{not json")
        wrong = os.path.join(self.tmp, "wrong.json")
        write_bytes(wrong, b'{"schema": "other/1", "harnesses": {}}')
        for path in (os.path.join(self.tmp, "absent.json"), garbage, wrong):
            code, out, err = self.run_quiet(["--json", "--floors", path])
            self.assertEqual((code, out), (2, ""), path)
            self.assertIn("engine_preflight: error", err)

    def test_the_check_word_is_optional(self):
        with_word = run_main(["check", "--json", "--floors", FLOORS], **at_floor())
        without = run_main(["--json", "--floors", FLOORS], **at_floor())
        self.assertEqual(with_word, without)

    def test_a_harness_filter_reads_only_the_requested_engines(self):
        code, report = self.check(["--harness", "agy"], agy=reading("1.3.3"))
        self.assertEqual([row["engine"] for row in report["engines"]], ["agy"])
        code, report = self.check(["--harness", "claude-code"], cli=reading("2.1.296"),
                                  desktop=reading("2.1.295"))
        self.assertEqual([row["engine"] for row in report["engines"]], ENGINE_ORDER[:2])


class TestDiscovery(PreflightCase):
    def test_the_session_jsonl_gives_the_newest_version_and_skips_a_partial_line(self):
        found = ep.read_transcript(SESSION)
        self.assertIsNone(found.error)
        self.assertEqual(found.text, "2.1.295")
        self.assertIn("claude-desktop", found.detail)
        self.assertIn("2026-10-10T04:26:19.825Z", found.detail)

    def test_a_very_long_line_does_not_hide_the_version(self):
        path = os.path.join(self.tmp, "long.jsonl")
        first = jsonl_line("2.1.250", "claude-desktop", "2026-10-10T04:00:00.000Z")
        filler = b'{"type":"x","pad":"' + b"a" * (600 * 1024) + b'"}\n'
        write_bytes(path, first + filler)
        found = ep.read_transcript(path)
        self.assertIsNone(found.error)
        self.assertEqual(found.text, "2.1.250")

    def test_session_files_lists_only_jsonl_files_directly_in_project_folders(self):
        root = os.path.join(self.tmp, "projects")
        for project, name, stamp in (("p1", "a.jsonl", 1000), ("p1", "b.jsonl", 3000),
                                     ("p2", "c.jsonl", 2000), ("p2", "d.txt", 9000)):
            path = os.path.join(self.folder("projects", project), name)
            write_bytes(path, b"{}\n")
            os.utime(path, (stamp, stamp))
        deep = os.path.join(self.folder("projects", "p1", "session", "subagents"), "e.jsonl")
        write_bytes(deep, b"{}\n")
        os.utime(deep, (99999, 99999))
        self.assertEqual([path for _, path in ep.session_files(root)],
                         [os.path.join(root, "p1", "b.jsonl"), os.path.join(root, "p2", "c.jsonl"),
                          os.path.join(root, "p1", "a.jsonl")])
        self.assertEqual(ep.session_files(os.path.join(self.tmp, "none")), [])

    def test_the_real_runner_reads_a_recorded_output_through_a_stub(self):
        stub = make_stub(self.tmp, "claude", "claude-version-output.txt")
        found = ep.discover_claude_cli(stub)
        self.assertIsNone(found.error)
        self.assertEqual(ep.parse_version(found.text)[0], (2, 1, 296))
        failing = make_stub(self.tmp, "broken", "claude-version-output.txt", code=3)
        self.assertIn("exited with code 3", ep.discover_claude_cli(failing).error)


if __name__ == "__main__":
    unittest.main()
