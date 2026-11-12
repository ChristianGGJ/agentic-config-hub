"""Tests for ecosystem_scaffolder.py: the four standard files, rendered from the skill assets."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "agentic-system-architect"
SCAF = SKILL / "scripts" / "ecosystem_scaffolder.py"
LOOP = SKILL / "scripts" / "loop_auditor.py"
HITL = SKILL / "scripts" / "hitl_gate_validator.py"
NEW4 = {
    "MANIFEST.md": "ecosystem-manifest-template.md",
    "HANDOFF.md": "ecosystem-handoff-template.md",
    "context/operating-envelope.md": "operating-envelope-template.md",
    "context/work-classes.md": "work-classes-pack-template.md",
}
OLD8 = {
    "README.md", "context/README.md", "context/architecture.md", "context/boundaries.md",
    "context/glossary.md", "skills/example-skill/SKILL.md", "agents/example-agent.md",
    "workflows/example-workflow.md",
}
NAME = "test-eco"


def run(script, *args):
    p = subprocess.run([sys.executable, "-I", "-B", str(script)] + [str(a) for a in args],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode("utf-8", "replace"), p.stderr.decode("utf-8", "replace")


def lf(path):
    return Path(path).read_bytes().decode("utf-8").replace("\r\n", "\n")


def files_under(root):
    return {p.relative_to(root).as_posix() for p in Path(root).rglob("*") if p.is_file()}


class ScaffolderTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="scaf-test-")
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def scaffold(self, *extra):
        code, out, err = run(SCAF, NAME, "--output", self.tmp, *extra)
        return code, out, err, Path(self.tmp) / NAME

    def test_dry_run_lists_twelve_files(self):
        code, out, _, root = self.scaffold("--dry-run", "--json")
        self.assertEqual(code, 0)
        listed = set(json.loads(out)["created"])
        self.assertEqual(listed, OLD8 | set(NEW4))
        self.assertEqual(len(listed), 12)
        self.assertFalse(root.exists())

    def test_real_run_writes_twelve_files(self):
        code, _, _, root = self.scaffold()
        self.assertEqual(code, 0)
        self.assertEqual(files_under(root), OLD8 | set(NEW4))

    def test_four_files_equal_templates_with_name_replaced(self):
        _, _, _, root = self.scaffold()
        for rel, asset in NEW4.items():
            expected = lf(SKILL / "assets" / asset).replace("__NAME__", NAME)
            self.assertEqual(lf(root / rel), expected, rel)

    def test_no_placeholder_or_parent_path_leaks(self):
        _, _, _, root = self.scaffold()
        for rel in files_under(root):
            text = lf(root / rel)
            self.assertNotIn("__NAME__", text, rel)
            self.assertNotIn("../../", text, rel)

    def test_pillars_agents_writes_root_files_and_agent_only(self):
        code, _, _, root = self.scaffold("--pillars", "agents")
        self.assertEqual(code, 0)
        self.assertEqual(files_under(root),
                         {"README.md", "MANIFEST.md", "HANDOFF.md", "agents/example-agent.md"})

    def test_generated_agent_and_workflow_pass_hub_gates(self):
        _, _, _, root = self.scaffold()
        code, out, _ = run(LOOP, root / "agents" / "example-agent.md", "--min-score", "90")
        self.assertEqual(code, 0, out)
        _, out, _ = run(HITL, root / "workflows" / "example-workflow.md", "--json")
        self.assertEqual(json.loads(out).get("result"), "PASS")

    def test_missing_template_exits_1_and_writes_nothing(self):
        fake = Path(self.tmp) / "skill"
        (fake / "scripts").mkdir(parents=True)
        (fake / "assets").mkdir()
        shutil.copy(str(SCAF), str(fake / "scripts" / "ecosystem_scaffolder.py"))
        for asset in list(NEW4.values())[:-1]:
            shutil.copy(str(SKILL / "assets" / asset), str(fake / "assets" / asset))
        out_dir = Path(self.tmp) / "out"
        code, _, err = run(fake / "scripts" / "ecosystem_scaffolder.py", NAME, "--output", out_dir)
        self.assertEqual(code, 1)
        self.assertIn("work-classes-pack-template.md", err)
        self.assertFalse((out_dir / NAME).exists())


if __name__ == "__main__":
    unittest.main()
