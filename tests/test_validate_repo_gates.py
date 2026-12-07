#!/usr/bin/env python3
"""Tests for two gates of validate_repo.py: a syntax check that leaves no file
behind, and a script-contract check that fails closed.

The module under test is loaded from the path in HUB_VALIDATE_REPO, defaulting
to scripts/validate_repo.py of this repository, so the same tests can be run
against a baseline copy.
"""

import contextlib
import importlib.util
import io
import json
import os
import tempfile
import unittest
from pathlib import Path

SCRIPT_CONTRACT_EXEMPT = {
    "C2": "unittest module, not a CLI tool",
    "C3": "unittest module, not a CLI tool",
}

REPO_ROOT = Path(__file__).resolve().parent.parent
MODULE_PATH = os.environ.get("HUB_VALIDATE_REPO") or str(
    REPO_ROOT / "scripts" / "validate_repo.py")
_spec = importlib.util.spec_from_file_location("validate_repo_under_test", MODULE_PATH)
validate_repo = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(validate_repo)


class SyntaxCheckTests(unittest.TestCase):
    def test_bad_script_fails_named_and_leaves_no_pyc(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scripts = root / "scripts"
            scripts.mkdir()
            (scripts / "good.py").write_text("X = 1\n", encoding="utf-8")
            (scripts / "bad.py").write_text("def broken(:\n", encoding="utf-8")
            passed, results = validate_repo.check_python_syntax(root)
            by_file = dict((r["file"], r) for r in results)
            self.assertFalse(passed)
            self.assertEqual(sorted(by_file), ["scripts/bad.py", "scripts/good.py"])
            self.assertFalse(by_file["scripts/bad.py"]["passed"])
            self.assertTrue(by_file["scripts/bad.py"]["error"])
            self.assertTrue(by_file["scripts/good.py"]["passed"])
            self.assertEqual(list(root.rglob("*.pyc")), [])
            self.assertEqual(list(root.rglob("__pycache__")), [])

    def test_clean_tree_passes_and_leaves_no_pyc(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tests").mkdir()
            (root / "tests" / "ok.py").write_text("Y = 2\n", encoding="utf-8")
            passed, results = validate_repo.check_python_syntax(root)
            self.assertTrue(passed)
            self.assertEqual(len(results), 1)
            self.assertEqual(list(root.rglob("*.pyc")), [])


class ContractFailClosedTests(unittest.TestCase):
    def check(self, report):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            (root / "scripts" / "script_contract_linter.py").write_text(
                "", encoding="utf-8")
            original = validate_repo.run_command
            validate_repo.run_command = lambda cmd, capture_output=True: (
                0, json.dumps(report), "")
            try:
                return validate_repo.check_script_contract(root)
            finally:
                validate_repo.run_command = original

    def test_missing_errors_key_fails(self):
        passed, res = self.check({"files_checked": 3, "warnings": 0})
        self.assertFalse(passed)
        self.assertIn("errors", res["error"])

    def test_non_integer_errors_fails(self):
        passed, res = self.check({"errors": "0"})
        self.assertFalse(passed)
        self.assertIn("errors", res["error"])

    def test_zero_errors_passes_even_with_warnings(self):
        passed, res = self.check({"errors": 0, "warnings": 5, "files_checked": 3})
        self.assertTrue(passed)
        self.assertEqual(res["errors"], 0)

    def test_errors_fail(self):
        passed, res = self.check({"errors": 2, "files_checked": 3})
        self.assertFalse(passed)
        self.assertEqual(res["errors"], 2)

    def test_missing_linter_fails_named(self):
        with tempfile.TemporaryDirectory() as tmp:
            passed, res = validate_repo.check_script_contract(Path(tmp))
        self.assertFalse(passed)
        self.assertIn("script_contract_linter.py", res["error"])

    def test_zero_files_checked_fails(self):
        passed, res = self.check({"errors": 0, "warnings": 0, "files_checked": 0})
        self.assertFalse(passed)
        self.assertIn("0 files", res["error"])

    def test_linter_exit_code_inconsistent_fails(self):
        for code, errors in ((2, 0), (1, 0)):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                (root / "scripts").mkdir()
                (root / "scripts" / "script_contract_linter.py").write_text(
                    "", encoding="utf-8")
                original = validate_repo.run_command
                validate_repo.run_command = lambda cmd, capture_output=True: (
                    code, json.dumps({"errors": errors, "files_checked": 3}), "")
                try:
                    passed, res = validate_repo.check_script_contract(root)
                finally:
                    validate_repo.run_command = original
            self.assertFalse(passed)
            self.assertIn("exit code", res["error"])


class PathologicalFileTests(unittest.TestCase):
    def test_recursion_error_file_fails_named_and_run_goes_on(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "scripts").mkdir()
            (root / "scripts" / "deep.py").write_text(
                "x = " + " + ".join(["1"] * 200000) + "\n", encoding="utf-8")
            (root / "scripts" / "fine.py").write_text("Z = 3\n", encoding="utf-8")
            passed, results = validate_repo.check_python_syntax(root)
        by_file = dict((r["file"], r) for r in results)
        self.assertFalse(passed)
        self.assertFalse(by_file["scripts/deep.py"]["passed"])
        self.assertTrue(by_file["scripts/deep.py"]["error"])
        self.assertTrue(by_file["scripts/fine.py"]["passed"])

    def test_docstring_no_longer_claims_py_compile(self):
        self.assertNotIn("py_compile", validate_repo.__doc__)


def _copy_file(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(src.read_bytes())


def _copy_minimal_upstream_tree(root):
    _copy_file(
        REPO_ROOT / "scripts" / "design_package_validator.py",
        root / "scripts" / "design_package_validator.py",
    )
    _copy_file(
        REPO_ROOT / "scripts" / "design_package_compiler.py",
        root / "scripts" / "design_package_compiler.py",
    )
    _copy_file(
        REPO_ROOT / "scripts" / "predev_bench.py",
        root / "scripts" / "predev_bench.py",
    )
    conf_src = REPO_ROOT / "standards" / "upstream-agentic-standard" / "conformance"
    conf_dst = root / "standards" / "upstream-agentic-standard" / "conformance"
    _copy_file(
        conf_src / "profiles" / "enterprise-erp.json",
        conf_dst / "profiles" / "enterprise-erp.json",
    )
    for schema in sorted((conf_src / "schemas").glob("*.json")):
        _copy_file(schema, conf_dst / "schemas" / schema.name)
    _copy_file(
        conf_src / "tests" / "valid" / "coni-minimal-design-package.json",
        conf_dst / "tests" / "valid" / "coni-minimal-design-package.json",
    )
    _copy_file(
        conf_src / "tests" / "invalid" / "blocking-open-question.json",
        conf_dst / "tests" / "invalid" / "blocking-open-question.json",
    )
    return conf_dst


class UpstreamStandardGateTests(unittest.TestCase):
    def test_real_repo_passes_upstream_standard_gate(self):
        passed, res = validate_repo.check_upstream_standard(REPO_ROOT)
        self.assertTrue(passed, res)
        self.assertGreater(res["json_files_parsed"], 0)
        self.assertGreaterEqual(len(res["valid_fixtures"]), 1)
        self.assertGreaterEqual(len(res["invalid_fixtures"]), 1)
        self.assertEqual(
            len(res["compiler_round_trips"]), len(res["valid_fixtures"])
        )
        self.assertTrue(all(item["passed"] for item in res["valid_fixtures"]))
        self.assertTrue(all(item["passed"] for item in res["invalid_fixtures"]))
        self.assertTrue(all(item["passed"] for item in res["compiler_round_trips"]))
        self.assertTrue(res["predev_bench"]["passed"])
        self.assertEqual(res["predev_bench"]["mode"], "json")
        self.assertEqual(res["errors"], [])

    def test_missing_conformance_tree_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            passed, res = validate_repo.check_upstream_standard(Path(tmp))
        self.assertFalse(passed)
        self.assertIn("conformance", res["error"])

    def test_missing_profile_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            conf_dst = _copy_minimal_upstream_tree(root)
            (conf_dst / "profiles" / "enterprise-erp.json").unlink()
            passed, res = validate_repo.check_upstream_standard(root)
        self.assertFalse(passed)
        self.assertIn("enterprise-erp.json", res["error"])

    def test_missing_validator_or_compiler_fails_closed(self):
        for script_name in ("design_package_validator.py", "design_package_compiler.py"):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                _copy_minimal_upstream_tree(root)
                (root / "scripts" / script_name).unlink()
                passed, res = validate_repo.check_upstream_standard(root)
            self.assertFalse(passed)
            self.assertIn(script_name, res["error"])

    def test_zero_fixtures_fails_closed(self):
        for folder in ("valid", "invalid"):
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                conf_dst = _copy_minimal_upstream_tree(root)
                for fixture in (conf_dst / "tests" / folder).glob("*.json"):
                    fixture.unlink()
                passed, res = validate_repo.check_upstream_standard(root)
            self.assertFalse(passed)
            self.assertIn("Zero .json fixtures", res["error"])

    def test_malformed_json_fixture_and_schema_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            conf_dst = _copy_minimal_upstream_tree(root)
            (conf_dst / "tests" / "valid" / "broken.json").write_text(
                "{not valid json", encoding="utf-8"
            )
            passed, res = validate_repo.check_upstream_standard(root)
        self.assertFalse(passed)
        self.assertIn("Malformed JSON", res["error"])

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            conf_dst = _copy_minimal_upstream_tree(root)
            (conf_dst / "schemas" / "broken.schema.json").write_text(
                "{not valid json", encoding="utf-8"
            )
            passed, res = validate_repo.check_upstream_standard(root)
        self.assertFalse(passed)
        self.assertIn("Malformed JSON", res["error"])

    def test_valid_fixture_failing_validation_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            conf_dst = _copy_minimal_upstream_tree(root)
            valid_file = conf_dst / "tests" / "valid" / "coni-minimal-design-package.json"
            data = json.loads(valid_file.read_text(encoding="utf-8"))
            del data["package_id"]
            valid_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
            passed, res = validate_repo.check_upstream_standard(root)
        self.assertFalse(passed)
        self.assertFalse(res["valid_fixtures"][0]["passed"])

    def test_invalid_fixture_mismatch_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            conf_dst = _copy_minimal_upstream_tree(root)
            inv_file = conf_dst / "tests" / "invalid" / "blocking-open-question.json"
            data = json.loads(inv_file.read_text(encoding="utf-8"))
            data["expected_errors"] = ["PBI_TECH_LEAK"]
            inv_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
            passed, res = validate_repo.check_upstream_standard(root)
        self.assertFalse(passed)
        self.assertFalse(res["invalid_fixtures"][0]["passed"])
        self.assertIn("mismatch", res["invalid_fixtures"][0]["error"].lower())

    def test_compiler_check_mismatch_fails_closed(self):
        stub_compiler = (
            "import json, pathlib, sys\n"
            "out = pathlib.Path(sys.argv[sys.argv.index('--out') + 1])\n"
            "if '--check' in sys.argv:\n"
            "    print(json.dumps({'passed': False, 'mode': 'check', "
            "'files_checked': ['business-review.md'], "
            "'mismatches': [{'code': 'E-OUTPUT-STALE', 'path': 'business-review.md', "
            "'reason': 'drifted'}]}))\n"
            "    sys.exit(1)\n"
            "out.mkdir(parents=True, exist_ok=True)\n"
            "(out / 'business-review.md').write_text('ok\\n', encoding='utf-8')\n"
            "print(json.dumps({'passed': True, 'mode': 'compile', "
            "'files_written': ['business-review.md']}))\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_minimal_upstream_tree(root)
            (root / "scripts" / "design_package_compiler.py").write_text(
                stub_compiler, encoding="utf-8"
            )
            passed, res = validate_repo.check_upstream_standard(root)
        self.assertFalse(passed)
        self.assertFalse(res["compiler_round_trips"][0]["passed"])
        self.assertIn("--check", res["compiler_round_trips"][0]["error"])

    def test_compiler_creating_agentic_specs_fails_closed(self):
        stub_compiler = (
            "import json, pathlib, sys\n"
            "out = pathlib.Path(sys.argv[sys.argv.index('--out') + 1])\n"
            "if '--check' in sys.argv:\n"
            "    print(json.dumps({'passed': True, 'mode': 'check', "
            "'files_checked': ['business-review.md'], 'mismatches': []}))\n"
            "    sys.exit(0)\n"
            "(out / 'agentic' / 'specs').mkdir(parents=True, exist_ok=True)\n"
            "(out / 'agentic' / 'specs' / 'SPEC-1.md').write_text('bad\\n', encoding='utf-8')\n"
            "print(json.dumps({'passed': True, 'mode': 'compile', "
            "'files_written': ['agentic/specs/SPEC-1.md']}))\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_minimal_upstream_tree(root)
            (root / "scripts" / "design_package_compiler.py").write_text(
                stub_compiler, encoding="utf-8"
            )
            passed, res = validate_repo.check_upstream_standard(root)
        self.assertFalse(passed)
        self.assertFalse(res["compiler_round_trips"][0]["passed"])
        self.assertIn("agentic/specs/", res["compiler_round_trips"][0]["error"])

    def test_main_json_wires_upstream_standard(self):
        patches = {
            "check_python_syntax": lambda r: (True, []),
            "check_script_contract": lambda r: (True, {"files_checked": 1, "errors": 0, "warnings": 0, "failing_files": []}),
            "check_agents": lambda r: (True, []),
            "check_workflows": lambda r: (True, []),
            "check_registration": lambda r: (True, []),
            "check_spawn_tool": lambda r: (True, {"holders": ["cs-a.md"], "count_ok": True, "error": "", "agents": []}),
            "check_upstream_standard": lambda r: (False, {"error": "simulated upstream failure"}),
        }
        originals = dict((name, getattr(validate_repo, name)) for name in patches)
        for name, fn in patches.items():
            setattr(validate_repo, name, fn)
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                exit_code = validate_repo.main(["--json"])
        finally:
            for name, fn in originals.items():
                setattr(validate_repo, name, fn)
        self.assertEqual(exit_code, 1)
        report = json.loads(buf.getvalue())
        self.assertFalse(report["passed"])
        self.assertIn("upstream_standard", report)
        self.assertFalse(report["upstream_standard"]["passed"])
        self.assertEqual(report["upstream_standard"]["results"]["error"], "simulated upstream failure")

    def test_missing_predev_bench_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_minimal_upstream_tree(root)
            (root / "scripts" / "predev_bench.py").unlink()
            passed, res = validate_repo.check_upstream_standard(root)
        self.assertFalse(passed)
        self.assertIn("predev_bench.py", res["error"])

    def test_predev_bench_failure_fails_closed(self):
        stub_bench = "import sys\nsys.stderr.write('bench fail\\n')\nsys.exit(1)\n"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_minimal_upstream_tree(root)
            (root / "scripts" / "predev_bench.py").write_text(stub_bench, encoding="utf-8")
            passed, res = validate_repo.check_upstream_standard(root)
        self.assertFalse(passed)
        self.assertFalse(res["predev_bench"]["passed"])
        self.assertEqual(res["predev_bench"]["mode"], "help")

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_minimal_upstream_tree(root)
            (root / "planning" / "upstream-ai-standard").mkdir(parents=True, exist_ok=True)
            (root / "scripts" / "predev_bench.py").write_text(stub_bench, encoding="utf-8")
            passed, res = validate_repo.check_upstream_standard(root)
        self.assertFalse(passed)
        self.assertFalse(res["predev_bench"]["passed"])
        self.assertEqual(res["predev_bench"]["mode"], "json")

    def test_invalid_fixture_missing_profile_sha256_fails_closed(self):
        stub_validator = (
            "import json, sys\n"
            "pkg = sys.argv[1]\n"
            "if 'invalid' in pkg.replace('\\\\', '/'):\n"
            "    print(json.dumps({'passed': False, 'profile_sha256': None, "
            "'errors': [{'code': 'BLOCKING_OPEN_QUESTION'}, {'code': 'UNCONFIRMED_BUSINESS_FLOW'}]}))\n"
            "    sys.exit(1)\n"
            "print(json.dumps({'passed': True, 'profile_sha256': 'a' * 64, 'errors': []}))\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _copy_minimal_upstream_tree(root)
            (root / "scripts" / "design_package_validator.py").write_text(
                stub_validator, encoding="utf-8"
            )
            passed, res = validate_repo.check_upstream_standard(root)
        self.assertFalse(passed)
        self.assertFalse(res["invalid_fixtures"][0]["passed"])
        self.assertIn("profile_sha256", res["invalid_fixtures"][0]["error"])


if __name__ == "__main__":
    unittest.main()
