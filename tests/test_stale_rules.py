"""Guard of the clauses W1 (paradigm-convergence) introduced and the rules they replaced.

Run: python -m unittest discover -s tests
Stdlib unittest only. This module proves text, not compliance: it guards the presence of the
clauses in the files that carry them and the absence of the rules they replaced, never that any
agent obeys them.

REQUIRED lists (file, literal) pairs that must be present (whitespace-collapsed, so a clause wrapped
across lines still matches). FORBIDDEN lists (literal, file globs,
reason) rows that must not appear; lines of a `## Change Log` section are exempt from FORBIDDEN.
"""
import glob
import os
import shutil
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED = [
    ("context/spawn-contract.md", "| S9 |"),
    ("context/spawn-contract.md", "The list is closed"),
    ("context/spawn-contract.md", "**Checking order.**"),
    ("AGENTS.md", "S1-S9"),
    ("templates/work-item-spec.md", "## 0. Original request"),
    ("templates/work-item-spec.md", "| # | Proves | Criterion (machine-checkable) | Check |"),
    ("skills/subagent-briefing/assets/briefing-config.hub.json", "0. Original request"),
    ("agents/cs-agentic-system-architect.md", "never summarized, reordered, merged or omitted"),
    ("agents/cs-agent-security-auditor.md", "Audited files"),
]

FORBIDDEN = [
    ("S1-S8",
     ["AGENTS.md", "CLAUDE.md", "context/*.md", "agents/cs-*.md", "templates/work-item-spec.md"],
     "replaced by S1-S9"),
    ("no other cases",
     ["templates/work-item-spec.md", "skills/spec-driven-workflow/SKILL.md"],
     "replaced by the reasoned cardinality rule"),
    ("spec_quotes[0]",
     ["skills/subagent-briefing/scripts/spawn_brief_builder.py"],
     "scope located by position (HUB-SEC-811 F1)"),
]


def _read(path):
    with open(path, "rb") as handle:
        return handle.read().decode("utf-8").replace("\r\n", "\n")


def _outside_change_log(text):
    """Return the lines that are not inside a `## Change Log` section."""
    kept = []
    in_log = False
    for line in text.split("\n"):
        if line.startswith("## "):
            in_log = line.strip().lower() == "## change log"
        if not in_log:
            kept.append(line)
    return kept


def scan(root):
    """Return finding strings; empty when REQUIRED all hold and no FORBIDDEN literal appears."""
    findings = []
    for rel, literal in REQUIRED:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            findings.append("%s: missing file (required literal %r)" % (rel, literal))
        elif " ".join(literal.split()) not in " ".join(_read(path).split()):
            findings.append("%s: required literal absent: %r" % (rel, literal))
    for literal, patterns, reason in FORBIDDEN:
        for pattern in patterns:
            paths = sorted(glob.glob(os.path.join(root, *pattern.split("/"))))
            if not paths and not any(ch in pattern for ch in "*?["):
                findings.append("%s: missing file (forbidden literal %r)" % (pattern, literal))
            for path in paths:
                if not os.path.isfile(path):
                    continue
                for line in _outside_change_log(_read(path)):
                    if literal in line:
                        rel = os.path.relpath(path, root).replace(os.sep, "/")
                        findings.append("%s: forbidden literal present: %r (%s)" % (rel, literal, reason))
                        break
    return findings


def _mirror(tmp):
    rels = set(r[0] for r in REQUIRED)
    for _literal, patterns, _reason in FORBIDDEN:
        for pattern in patterns:
            for path in glob.glob(os.path.join(ROOT, *pattern.split("/"))):
                rels.add(os.path.relpath(path, ROOT).replace(os.sep, "/"))
    for rel in rels:
        dst = os.path.join(tmp, *rel.split("/"))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(os.path.join(ROOT, *rel.split("/")), dst)


def _write(path, text):
    with open(path, "wb") as handle:
        handle.write(text.encode("utf-8"))


class StaleRulesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="stale-rules-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        _mirror(self.tmp)

    def test_repo_is_clean(self):
        self.assertEqual(scan(ROOT), [])

    def test_forbidden_literal_is_reported(self):
        path = os.path.join(self.tmp, "AGENTS.md")
        _write(path, _read(path) + "\nS1-S8\n")
        self.assertTrue(any("S1-S8" in f for f in scan(self.tmp)))

    def test_missing_required_literal_is_reported(self):
        path = os.path.join(self.tmp, "AGENTS.md")
        _write(path, _read(path).replace("S1-S9", ""))
        self.assertTrue(any("S1-S9" in f for f in scan(self.tmp)))

    def test_change_log_is_exempt(self):
        path = os.path.join(self.tmp, "AGENTS.md")
        _write(path, _read(path) + "\n## Change Log\n\n| v1 | S1-S8 became S1-S9 |\n")
        self.assertEqual(scan(self.tmp), [])


if __name__ == "__main__":
    unittest.main()
