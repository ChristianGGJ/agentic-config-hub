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

    def test_existing_target_without_force_exits_1_and_changes_nothing(self):
        _, _, _, root = self.scaffold()
        before = {rel: (root / rel).read_bytes() for rel in files_under(root)}
        code, _, err, _ = self.scaffold()
        self.assertEqual(code, 1)
        self.assertIn("--force", err)
        after = {rel: (root / rel).read_bytes() for rel in files_under(root)}
        self.assertEqual(before, after)

    def test_force_keeps_manifest_and_handoff_byte_for_byte(self):
        _, _, _, root = self.scaffold()
        owner = b"OWNER WORDS OF RECORD\r\nline two\n"
        for rel in ("MANIFEST.md", "HANDOFF.md"):
            (root / rel).write_bytes(owner)
        (root / "README.md").write_bytes(b"edited\n")
        code, out, _, _ = self.scaffold("--force", "--json")
        self.assertEqual(code, 0)
        for rel in ("MANIFEST.md", "HANDOFF.md"):
            self.assertEqual((root / rel).read_bytes(), owner, rel)
        self.assertNotEqual((root / "README.md").read_bytes(), b"edited\n")
        created = json.loads(out)["created"]
        self.assertNotIn("MANIFEST.md", created)
        self.assertNotIn("HANDOFF.md", created)
        self.assertEqual(len(created), 10)

    def test_force_names_kept_files_in_text_output(self):
        self.scaffold()
        code, out, _, _ = self.scaffold("--force")
        self.assertEqual(code, 0)
        self.assertIn("Kept", out)
        self.assertIn("MANIFEST.md", out)

    def test_force_on_first_run_writes_both_files(self):
        code, _, _, root = self.scaffold("--force")
        self.assertEqual(code, 0)
        self.assertEqual(files_under(root), OLD8 | set(NEW4))

    def test_no_hub_or_layout_path_in_generated_output(self):
        _, _, _, root = self.scaffold()
        for rel in files_under(root):
            text = lf(root / rel)
            for bad in ("../", "spawn-contract", "ecosystems/", "agentic/"):
                self.assertNotIn(bad, text, "%s contains %s" % (rel, bad))

    def test_generated_files_name_both_packs(self):
        _, _, _, root = self.scaffold()
        for rel in ("context/README.md", "agents/example-agent.md", "workflows/example-workflow.md"):
            text = " ".join(lf(root / rel).split())
            for pack in ("work-classes.md", "operating-envelope.md"):
                self.assertIn(pack, text, "%s lacks %s" % (rel, pack))

    def test_no_git_command_in_generated_agent_or_workflow(self):
        _, _, _, root = self.scaffold()
        for rel in ("agents/example-agent.md", "workflows/example-workflow.md"):
            self.assertNotIn("git ", lf(root / rel).lower(), rel)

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
