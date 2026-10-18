"""Regression test: the CLI scripts of four skills print ASCII under a cp1252 stdout.

Covers skill-security-auditor, ai-security, skill-tester and mcp-server-builder.
Every script runs as a subprocess with PYTHONIOENCODING=cp1252, inside a fresh
temporary directory that also holds every input it needs. Nothing is imported and
nothing is written inside the repository.

The skills root comes from HUB_SKILLS_DIR and defaults to <repository>/skills.

Run: py -B tests/test_skill_cli_ascii.py
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKILLS = os.environ.get("HUB_SKILLS_DIR") or os.path.join(REPO, "skills")

SKILL_NAMES = ["skill-security-auditor", "ai-security", "skill-tester", "mcp-server-builder"]


def cli_scripts():
    """Every script of the four skills that has a command-line entry point."""
    found = []
    for skill in SKILL_NAMES:
        folder = os.path.join(SKILLS, skill, "scripts")
        for name in sorted(os.listdir(folder)):
            path = os.path.join(folder, name)
            if not name.endswith(".py"):
                continue
            with open(path, encoding="utf-8", errors="replace") as handle:
                if "__main__" in handle.read():
                    found.append((skill, name, path))
    return found


def run(args, cwd, extra_env=None, stdin=None):
    env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONDONTWRITEBYTECODE="1")
    env.pop("PYTHONPATH", None)
    env.update(extra_env or {})
    proc = subprocess.run([sys.executable, "-B"] + args, cwd=cwd, env=env, input=stdin,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    return proc.returncode, proc.stdout, proc.stderr


def is_ascii(data):
    return all(b < 128 for b in data)


class HelpIsAscii(unittest.TestCase):
    def test_every_cli_answers_help_in_ascii(self):
        scripts = cli_scripts()
        self.assertTrue(scripts, "no CLI script found under %s" % SKILLS)
        with tempfile.TemporaryDirectory() as tmp:
            for skill, name, path in scripts:
                with self.subTest(script="%s/%s" % (skill, name)):
                    code, out, err = run([path, "--help"], tmp)
                    self.assertEqual(code, 0, err.decode("utf-8", "replace")[-300:])
                    self.assertTrue(is_ascii(out + err), "non-ASCII in --help output")


class ReportsAreAscii(unittest.TestCase):
    def test_skill_security_auditor_report_is_ascii(self):
        script = os.path.join(SKILLS, "skill-security-auditor", "scripts", "skill_security_auditor.py")
        with tempfile.TemporaryDirectory() as tmp:
            skill = os.path.join(tmp, "demo-skill")
            os.makedirs(os.path.join(skill, "scripts"))
            with open(os.path.join(skill, "SKILL.md"), "w", encoding="utf-8") as handle:
                handle.write('---\nname: "demo-skill"\ndescription: "Use when testing."\n---\n# Demo\n')
            with open(os.path.join(skill, "scripts", "tool.py"), "w", encoding="utf-8") as handle:
                handle.write("import os\nos.system('echo hi')\n")
            code, out, err = run([script, skill], tmp)
            self.assertIn(code, (0, 1, 2), err.decode("utf-8", "replace")[-300:])
            self.assertTrue(out, "the report is empty")
            self.assertTrue(is_ascii(out + err), "non-ASCII in the audit report")

    def test_quality_scorer_text_report_is_ascii(self):
        script = os.path.join(SKILLS, "skill-tester", "scripts", "quality_scorer.py")
        with tempfile.TemporaryDirectory() as tmp:
            skill = os.path.join(tmp, "demo-skill")
            os.makedirs(os.path.join(skill, "scripts"))
            with open(os.path.join(skill, "SKILL.md"), "w", encoding="utf-8") as handle:
                handle.write('---\nname: "demo-skill"\ndescription: "Use when testing."\n---\n# Demo\n')
            code, out, err = run([script, skill], tmp)
            self.assertTrue(out, "the report is empty: %s" % err.decode("utf-8", "replace")[-300:])
            self.assertTrue(is_ascii(out + err), "non-ASCII in the quality report")


class OpenapiWithoutYaml(unittest.TestCase):
    SPEC = {"openapi": "3.0.0", "info": {"title": "t", "version": "1"},
            "paths": {"/ping": {"get": {"operationId": "ping", "summary": "Ping",
                                        "responses": {"200": {"description": "ok"}}}}}}

    def setUp(self):
        self.script = os.path.join(SKILLS, "mcp-server-builder", "scripts", "openapi_to_mcp.py")

    def _blocked_yaml_env(self, tmp):
        block = os.path.join(tmp, "block")
        os.makedirs(block)
        with open(os.path.join(block, "yaml.py"), "w", encoding="utf-8") as handle:
            handle.write("raise ImportError('PyYAML hidden by the test')\n")
        return {"PYTHONPATH": block}

    def test_json_input_works_without_pyyaml(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = os.path.join(tmp, "spec.json")
            with open(spec, "w", encoding="utf-8") as handle:
                json.dump(self.SPEC, handle)
            out_dir = os.path.join(tmp, "out")
            code, out, err = run([self.script, "--input", spec, "--server-name", "demo",
                                  "--output-dir", out_dir, "--json"], tmp, self._blocked_yaml_env(tmp))
            self.assertEqual(code, 0, err.decode("utf-8", "replace")[-300:])
            self.assertEqual(json.loads(out.decode("ascii"))["tools_generated"], 1)

    def test_yaml_input_without_pyyaml_is_a_one_line_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            spec = os.path.join(tmp, "spec.yaml")
            with open(spec, "w", encoding="utf-8") as handle:
                handle.write("openapi: 3.0.0\ninfo:\n  title: t\n  version: '1'\npaths: {}\n")
            code, out, err = run([self.script, "--input", spec, "--server-name", "demo",
                                  "--output-dir", os.path.join(tmp, "out")], tmp, self._blocked_yaml_env(tmp))
            text = err.decode("utf-8", "replace")
            self.assertNotEqual(code, 0)
            self.assertNotIn("Traceback", text)
            self.assertEqual(len(text.strip().splitlines()), 1, text)


if __name__ == "__main__":
    unittest.main()
