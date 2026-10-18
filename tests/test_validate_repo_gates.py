#!/usr/bin/env python3
"""Tests for two gates of validate_repo.py: a syntax check that leaves no file
behind, and a script-contract check that fails closed.

The module under test is loaded from the path in HUB_VALIDATE_REPO, defaulting
to scripts/validate_repo.py of this repository, so the same tests can be run
against a baseline copy.
"""

import importlib.util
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


if __name__ == "__main__":
    unittest.main()
