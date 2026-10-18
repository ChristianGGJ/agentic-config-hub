#!/usr/bin/env python3
"""Tests for the script contract linter, and especially for its recall.

This tool had no tests, which is an odd gap for the one thing standing between
the repository and its own stated standards. It matters concretely: the linter
reported 0 errors and 0 warnings across the runtime while 38 Spanish lines sat
in it, including operator-facing escalation strings, MCP tool descriptions that
travel over the protocol, and an entire TUI dashboard. The vocabulary simply did
not contain the commonest Spanish function words, so nothing reached the
two-marker threshold.

The cases below are the real lines that escaped, kept as fixtures. A rule that
once failed silently is worth a regression test in the exact shape it failed.

Python 3.8+ standard library only.
"""

import contextlib
import io
import json
import os
import shutil
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import script_contract_linter as L   # noqa: E402


SCRIPT_CONTRACT_EXEMPT = {
    "C7": "This module tests the non-ASCII rules, so it must contain a non-ASCII "
          "fixture to assert against. Removing it would leave C7's comment path "
          "untested, which is the path that let accented section headers through.",
    "C8": "The fixtures are the real Spanish lines that escaped detection, kept "
          "verbatim. A regression test for a language rule has to hold samples of "
          "that language; exempting this file is what lets the rule be tested at "
          "all without the test file itself failing the gate.",
}


#: Verbatim lines that passed the gate before the vocabulary was widened.
ESCAPED_BEFORE = [
    "Contrato desconocido o no registrado en el sistema",
    "H2 'exit_conditions' debe ser un diccionario de condiciones.",
    "H4 verdict debe ser estrictamente 'PASS' o 'FAIL'.",
    "Identificador de la tarea productora opcional.",
    "Tipo de contrato opcional (H1, H2, H3, H4, H5).",
    "Superpaso concluido exitosamente en Claude Code.",
    "Invocacion de Remediacion Quirurgica Desatendida para la tarea",
    "Fachada unificada y retrocompatible de adaptadores de Harness.",
    "Estancamiento cognitivo detectado en dos ciclos consecutivos",
    "Simula la compilacion sin escribir archivos en disco",
    "Detecta y remueve locks huerfanos resolviendo archivos puntero",
    "No hay ejecuciones registradas en el execution_ledger",
]

#: English prose that must stay clean. A warning rule that cries wolf gets muted.
MUST_STAY_CLEAN = [
    "Return the task_ids whose contracts were promoted successfully.",
    "O(1) cache-invalidation check with no read locks.",
    "Promote into committed_contracts atomically, or roll the superstep back.",
    "The son of the previous node inherits no approval from its parent.",
    "Compute sin(theta) and store it in y for the next iteration.",
    "A contract that fails acceptance returns to its producer for remediation.",
]


class TestSpanishRecall(unittest.TestCase):
    """Every line that escaped must now be caught."""

    def test_previously_escaping_lines_are_detected(self):
        missed = [t for t in ESCAPED_BEFORE
                  if len(L.spanish_markers(t)) < L.SPANISH_MIN_MARKERS]
        self.assertEqual(
            missed, [],
            "these Spanish lines still slip past C8; the vocabulary is the "
            "binding constraint, not the threshold")

    def test_english_prose_is_not_flagged(self):
        flagged = [t for t in MUST_STAY_CLEAN
                   if len(L.spanish_markers(t)) >= L.SPANISH_MIN_MARKERS]
        self.assertEqual(flagged, [], "false positives on English prose")

    def test_excluded_tokens_are_absent_from_the_vocabulary(self):
        """The two lists were documented separately once, and drifted."""
        self.assertEqual(L.SPANISH_MARKERS & L.EXCLUDED_MARKERS, frozenset())

    def test_a_word_list_is_not_prose(self):
        """The ratio guard, so this module's own vocabulary is not a violation."""
        vocabulary = " ".join(sorted(L.SPANISH_MARKERS)[:40])
        self.assertEqual(L.spanish_markers(vocabulary), set())

    def test_quoting_a_term_is_not_writing_in_it(self):
        """Documenting the rule must not trip the rule."""
        comment = ('excludes tokens that are also English words, such as "de" '
                   'and "la", because flagging English prose mutes the rule')
        self.assertLess(
            len(L.spanish_markers(L.strip_quoted(comment))),
            L.SPANISH_MIN_MARKERS)

    def test_stripping_quotes_does_not_hide_real_spanish(self):
        comment = 'el validador de contratos "H2" no acepta un diccionario vacio'
        self.assertGreaterEqual(
            len(L.spanish_markers(L.strip_quoted(comment))),
            L.SPANISH_MIN_MARKERS)


class TestFileLevelRules(unittest.TestCase):
    """C7 and C8 over a real file, since that is how the gate runs."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="linter-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _check(self, source):
        path = os.path.join(self.tmp, "sample.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(source)
        findings, _notes, _meta = L.check_file(path, REPO_ROOT)
        return {(f.rule, f.line) for f in findings}

    def test_spanish_comment_is_reported(self):
        rules = {r for r, _ in self._check(
            '"""Doc."""\n# el motor de contratos valida cada campo requerido\n')}
        self.assertIn("C8", rules)

    def test_spanish_string_is_reported(self):
        rules = {r for r, _ in self._check(
            '"""Doc."""\nMSG = "Campo requerido ausente en el contrato tipado"\n')}
        self.assertIn("C8", rules)

    def test_non_ascii_comment_is_reported(self):
        """C7 read only string constants, so accented headers sat unflagged."""
        rules = {r for r, _ in self._check(
            '"""Doc."""\n# CONTRATOS CANÓNICOS\nVALUE = 1\n')}
        self.assertIn("C7", rules)

    def test_clean_english_module_reports_nothing(self):
        self.assertEqual(self._check(
            '"""A module that states its purpose in English."""\n'
            '# Promote the staged artifact once acceptance passes.\n'
            'LIMIT = 3\n'), set())


class TestC2OnParserSubclasses(unittest.TestCase):
    """A subclass of argparse.ArgumentParser satisfies C2 when it is called."""

    TAIL = ('    p.add_argument("--json", action="store_true", help="json")\n'
            '    p.parse_args()\n\n\nif __name__ == "__main__":\n    main()\n')

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="linter-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _rules(self, source):
        path = os.path.join(self.tmp, "sample.py")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(source)
        findings, _notes, _meta = L.check_file(path, REPO_ROOT)
        return {f.rule for f in findings}

    def test_dotted_base_satisfies_c2(self):
        self.assertNotIn("C2", self._rules(
            '"""Tool."""\nimport argparse\n\n\nclass P(argparse.ArgumentParser):\n'
            '    pass\n\n\ndef main():\n    p = P(description="x")\n' + self.TAIL))

    def test_from_import_base_satisfies_c2(self):
        self.assertNotIn("C2", self._rules(
            '"""Tool."""\nfrom argparse import ArgumentParser\n\n\n'
            'class P(ArgumentParser):\n    pass\n\n\n'
            'def main():\n    p = P(description="x")\n' + self.TAIL))

    def test_two_level_subclass_satisfies_c2(self):
        self.assertNotIn("C2", self._rules(
            '"""Tool."""\nimport argparse\n\n\nclass A(argparse.ArgumentParser):\n'
            '    pass\n\n\nclass B(A):\n    pass\n\n\n'
            'def main():\n    p = B(description="x")\n' + self.TAIL))

    def test_subclass_defined_inside_a_function_satisfies_c2(self):
        self.assertNotIn("C2", self._rules(
            '"""Tool."""\nimport argparse\n\n\ndef main():\n'
            '    class _P(argparse.ArgumentParser):\n        pass\n'
            '    p = _P(description="x")\n' + self.TAIL))

    def test_class_without_a_parser_base_still_fires_c2(self):
        self.assertIn("C2", self._rules(
            '"""Tool."""\nimport sys\n\n\nclass P(object):\n'
            '    def add_argument(self, *a, **k):\n        pass\n\n\n'
            'def main():\n    p = P()\n    p.add_argument("--json")\n'
            '    sys.exit(0)\n\n\nif __name__ == "__main__":\n    main()\n'))

    def test_subclass_never_called_still_fires_c2(self):
        self.assertIn("C2", self._rules(
            '"""Tool."""\nimport argparse\nimport sys\n\n\n'
            'class P(argparse.ArgumentParser):\n    pass\n\n\n'
            'def main():\n    print("--json")\n    sys.exit(0)\n\n\n'
            'if __name__ == "__main__":\n    main()\n'))


class TestTargetsAreNeverDropped(unittest.TestCase):
    """A target the shell did not expand, or that does not exist, is not a pass."""

    def run_main(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = L.main(argv)
        return code, out.getvalue(), err.getvalue()

    def test_missing_target_exits_2_with_one_line(self):
        code, _out, err = self.run_main(
            [os.path.join(REPO_ROOT, "no_such_folder_here"), "--json"])
        self.assertEqual(code, 2)
        self.assertEqual(len(err.strip().splitlines()), 1)

    def test_glob_matching_nothing_exits_2(self):
        code, _out, err = self.run_main(
            [os.path.join(REPO_ROOT, "no_such_dir_*", "scripts", ""), "--json"])
        self.assertEqual(code, 2)
        self.assertTrue(err.strip())

    def test_glob_is_expanded_by_the_linter(self):
        tmp = tempfile.mkdtemp()
        try:
            for name in ("a", "b"):
                os.makedirs(os.path.join(tmp, name, "scripts"))
                with open(os.path.join(tmp, name, "scripts", "t.py"), "w") as fh:
                    fh.write('"""T."""\nX = 1\n')
            code, out, _err = self.run_main(
                [os.path.join(tmp, "*", "scripts", ""), "--json"])
        finally:
            shutil.rmtree(tmp)
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["files_checked"], 2)


class TestTheRepositoryItselfIsClean(unittest.TestCase):
    """The gate must be green on the repository it guards.

    Guards against the reverse failure too: if someone widens the vocabulary
    until it flags English, this fails immediately rather than at review time.
    """

    def test_runtime_and_tests_carry_no_findings(self):
        targets = L.collect_files([os.path.join(REPO_ROOT, "scripts"),
                                   os.path.join(REPO_ROOT, "mcp_servers"),
                                   os.path.join(REPO_ROOT, "tests")])
        offenders = []
        for path in targets:
            findings, _notes, _meta = L.check_file(path, REPO_ROOT)
            for finding in findings:
                offenders.append("%s:%d %s %s" % (
                    os.path.relpath(path, REPO_ROOT), finding.line,
                    finding.rule, finding.message[:60]))
        self.assertEqual(offenders, [], "\n".join(offenders))


if __name__ == "__main__":
    unittest.main()
