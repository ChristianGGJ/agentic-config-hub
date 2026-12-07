#!/usr/bin/env python3
"""Unified repository quality gate validator.

Part of the meta-infrastructure for agentic-config-hub.
Checks (both planes: hub root + every versioned ecosystem under ecosystems/,
skipping the git-ignored ecosystems/_local/):
1. Python script syntax compilation (in-process compile(), no .pyc written).
2. Agent loop safety audits (loop_auditor.py >= 90).
3. Workflow HITL gate validation (hitl_gate_validator.py == PASS).
4. Registration drift (agent_compiler.py --check over every agents/cs-*.md).
5. Spawn tool (only the orchestrator, exactly one agent, lists agent_spawn).

Exits 0 on success, 1 on failure.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

def run_command(cmd, capture_output=True):
    """Run a system command and return (returncode, stdout, stderr)."""
    # A child that imports a sibling module would write its .pyc cache into the
    # tree; the gate must leave the tree as it found it.
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        res = subprocess.run(
            cmd,
            stdout=subprocess.PIPE if capture_output else None,
            stderr=subprocess.PIPE if capture_output else None,
            text=True,
            check=False,
            env=env
        )
        return res.returncode, res.stdout or "", res.stderr or ""
    except Exception as exc:
        return -1, "", str(exc)

def iter_ecosystem_dirs(repo_root):
    """Yield versioned product ecosystems under ecosystems/ (skips _local)."""
    eco_root = repo_root / "ecosystems"
    if not eco_root.is_dir():
        return
    for eco in sorted(eco_root.iterdir()):
        if eco.is_dir() and eco.name != "_local":
            yield eco

def check_python_syntax(repo_root):
    """Find all .py files in scripts/ and skills/*/scripts/ and compile them."""
    python_files = []
    
    # 1. Scripts at root/scripts/
    scripts_dir = repo_root / "scripts"
    if scripts_dir.is_dir():
        python_files.extend(scripts_dir.glob("*.py"))
        
    # 2. Scripts in skills/*/scripts/
    skills_dir = repo_root / "skills"
    if skills_dir.is_dir():
        for skill_dir in skills_dir.iterdir():
            if skill_dir.is_dir():
                skill_scripts = skill_dir / "scripts"
                if skill_scripts.is_dir():
                    python_files.extend(skill_scripts.glob("*.py"))

    # 3. Product plane: scripts in ecosystems/*/skills/*/scripts/
    for eco in iter_ecosystem_dirs(repo_root):
        for eco_scripts in (eco / "skills").glob("*/scripts"):
            if eco_scripts.is_dir():
                python_files.extend(eco_scripts.glob("*.py"))

    # 4. Phase 2 runtime surface. These directories were outside the validator's
    #    reach entirely until the Phase 3 audit (finding F1), so nothing in them
    #    was ever compiled by the gate.
    for extra in ("mcp_servers", "tests"):
        extra_dir = repo_root / extra
        if extra_dir.is_dir():
            python_files.extend(extra_dir.glob("*.py"))

    results = []
    all_passed = True
    for py_file in sorted(python_files):
        rel_path = py_file.relative_to(repo_root)
        # In-process compile: py_compile would write __pycache__/*.pyc next to
        # every file, so a validation run would leave the tree changed.
        error = ""
        try:
            compile(py_file.read_bytes(), str(py_file), "exec")
        except (SyntaxError, ValueError, OSError, RecursionError, MemoryError) as exc:
            error = "%s: %s" % (type(exc).__name__, exc)
        passed = not error
        if not passed:
            all_passed = False
        results.append({
            "file": str(rel_path.as_posix()),
            "passed": passed,
            "error": error
        })
    return all_passed, results

def check_script_contract(repo_root):
    """Run the script contract linter over the repository's Python tooling.

    Compiling a file proves it parses. It proves nothing about the four rules
    CLAUDE.md actually mandates for scripts: stdlib-only, --help, --json, and
    ASCII-safe output. Before the Phase 3 audit (finding F1) none of those was
    checked anywhere, so this gate reported PASS on files it had only parsed.

    One linter run covers scripts/, mcp_servers/, tests/ and every skills/*/scripts/
    folder that exists, so a skill's tooling is judged by the same contract.

    Errors fail the gate. Warnings (C7 normalization debt) are reported and do not.
    """
    linter = repo_root / "scripts" / "script_contract_linter.py"
    if not linter.is_file():
        return False, {"error": "script_contract_linter.py not found: the "
                                "script contract gate cannot run"}

    targets = [str(repo_root / d) for d in ("scripts", "mcp_servers", "tests")
               if (repo_root / d).is_dir()]
    skills_dir = repo_root / "skills"
    if skills_dir.is_dir():
        targets += [str(p) for p in sorted(skills_dir.glob("*/scripts")) if p.is_dir()]
    cmd = [sys.executable, str(linter)] + targets + ["--json"]
    code, stdout, stderr = run_command(cmd)
    try:
        report = json.loads(stdout)
    except (ValueError, TypeError):
        return False, {"error": "linter produced no parseable JSON",
                       "stderr": (stderr or "")[:400]}

    errors = report.get("errors") if isinstance(report, dict) else None
    if isinstance(errors, bool) or not isinstance(errors, int):
        return False, {"error": "linter JSON has a missing or non-integer 'errors' key",
                       "stderr": (stderr or "")[:400]}

    files_checked = report.get("files_checked", 0)
    if isinstance(files_checked, bool) or not isinstance(files_checked, int) \
            or files_checked <= 0:
        return False, {"error": "linter checked 0 files: nothing was judged",
                       "stderr": (stderr or "")[:400]}
    # Without --strict the linter exits 0 even with errors in the report; exit 1
    # is only consistent with errors > 0, and any other code is a linter failure.
    if code not in (0, 1) or (code == 1 and errors == 0):
        return False, {"error": "linter exit code %s is inconsistent with its "
                                "report (%d errors)" % (code, errors),
                       "stderr": (stderr or "")[:400]}

    return errors == 0, {
        "files_checked": files_checked,
        "errors": errors,
        "warnings": report.get("warnings", 0),
        "by_rule": report.get("by_rule", {}),
        "failing_files": [r["file"] for r in report.get("results", [])
                          if r.get("errors")],
    }


def only_report_missing(stdout):
    """True when the compiler's JSON shows no error and the only drift is the
    temporary report not existing yet (a missing report always reads as drift)."""
    try:
        data = json.loads(stdout)
    except (ValueError, TypeError):
        return False
    drift = data.get("drift", [])
    return (not data.get("errors") and bool(drift)
            and all(d.get("path") == data.get("report") and d.get("state") == "missing"
                    for d in drift))


def check_registration(repo_root):
    """Run the compiler's drift check over every agents/cs-*.md source.

    The report goes to a temporary file so the check never writes to the tree.

    Deliberate deviation from "exit 0 only": a compiler exit counts as PASS
    when it exits 0, or when its sole drift is the temporary report being
    missing (a fresh temporary report always reads as drift). A missing report
    alongside a drifted agent output, or any compiler error, still fails.

    Also fails on a compiled agent (.claude/agents/*.md, .agents/agents/*.md)
    whose name has no agents/<name>.md source.
    """
    agents_dir = repo_root / "agents"
    sources = sorted(agents_dir.glob("cs-*.md")) if agents_dir.is_dir() else []
    compiler = repo_root / "scripts" / "agent_compiler.py"
    if not compiler.is_file():
        return False, [{"file": "scripts/agent_compiler.py", "passed": False,
                        "error": "Compiler script not found"}]

    results = []
    all_passed = True
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / "compile-report.json"
        for source in sources:
            cmd = [sys.executable, str(compiler), "--agent", str(source),
                   "--target", "all", "--check", "--json", "--report", str(report)]
            code, stdout, stderr = run_command(cmd)
            passed = (code == 0) or only_report_missing(stdout)
            if not passed:
                all_passed = False
            detail = (stderr.strip() or stdout.strip())[-400:]
            results.append({
                "file": source.relative_to(repo_root).as_posix(),
                "passed": passed,
                "error": "" if passed else (detail or "agent_compiler.py exited with code %d" % code),
            })

    source_names = set(s.stem for s in sources)
    for compiled_dir in (".claude/agents", ".agents/agents"):
        folder = repo_root / compiled_dir
        if not folder.is_dir():
            continue
        for compiled in sorted(folder.glob("*.md")):
            if compiled.stem in source_names:
                continue
            all_passed = False
            results.append({
                "file": compiled.relative_to(repo_root).as_posix(),
                "passed": False,
                "error": "compiled agent %r has no agents/%s.md source"
                         % (compiled.stem, compiled.stem),
            })
    return all_passed, results


def read_frontmatter(path):
    """Read the leading frontmatter of an agent source as {key: parsed value}.

    One `key: <json>` per line; a value that is not JSON is kept as a string.
    """
    data = {}
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return data
    for line in lines[1:]:
        if line.strip() == "---":
            break
        key, sep, value = line.partition(":")
        if not sep:
            continue
        value = value.strip()
        try:
            data[key.strip()] = json.loads(value)
        except ValueError:
            data[key.strip()] = value
    return data


def read_allowed_spawners(repo_root):
    """Names in backticks from the spawn table of context/spawn-contract.md section 1.

    A row counts when its second cell starts with Yes (bold markers ignored).
    Returns None when the contract or its section 1 is missing.
    """
    contract = repo_root / "context" / "spawn-contract.md"
    if not contract.is_file():
        return None
    names = []
    in_section = False
    found = False
    for line in contract.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            if in_section:
                break
            in_section = line.startswith("## 1.")
            found = found or in_section
            continue
        if not in_section or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or not cells[1].replace("*", "").lower().startswith("yes"):
            continue
        names.extend(re.findall(r"`([^`]+)`", cells[0]))
    return names if found else None


def check_spawn_tool(repo_root):
    """Exactly one agent, the orchestrator, may list agent_spawn in its tools.

    The holder must also be named as an allowed spawner in the spawn table of
    context/spawn-contract.md section 1, when that contract exists.
    """
    allowed = read_allowed_spawners(repo_root)
    agents_dir = repo_root / "agents"
    sources = sorted(agents_dir.glob("cs-*.md")) if agents_dir.is_dir() else []

    results = []
    holders = []
    all_passed = True
    for source in sources:
        meta = read_frontmatter(source)
        tools = meta.get("tools", [])
        role = meta.get("role", "")
        spawns = isinstance(tools, list) and "agent_spawn" in tools
        error = ""
        if spawns:
            holders.append(source.name)
            if role != "orchestrator":
                error = "role %r lists agent_spawn; only an orchestrator may" % role
                all_passed = False
            elif allowed is not None and source.stem not in allowed:
                error = ("agent_spawn holder %r is not named in the spawn table of "
                         "context/spawn-contract.md section 1" % source.stem)
                all_passed = False
        results.append({
            "file": source.relative_to(repo_root).as_posix(),
            "role": role,
            "has_agent_spawn": spawns,
            "passed": not error,
            "error": error,
        })
    count_ok = (len(holders) == 1)
    if not count_ok:
        all_passed = False
    return all_passed, {
        "holders": holders,
        "count_ok": count_ok,
        "error": "" if count_ok else
                 "%d agents list agent_spawn; exactly one is required" % len(holders),
        "agents": results,
    }


def check_agents(repo_root):
    """Run loop_auditor.py on all agents/cs-*.md files."""
    agents_dir = repo_root / "agents"
    agent_files = sorted(agents_dir.glob("cs-*.md")) if agents_dir.is_dir() else []

    # Product plane: audit every agent in every versioned ecosystem too.
    for eco in iter_ecosystem_dirs(repo_root):
        eco_agents = eco / "agents"
        if eco_agents.is_dir():
            agent_files.extend(sorted(
                f for f in eco_agents.glob("*.md") if f.name.lower() != "readme.md"
            ))

    if not agent_files:
        return True, []

    auditor_path = repo_root / "skills" / "agentic-system-architect" / "scripts" / "loop_auditor.py"
    
    if not auditor_path.is_file():
        return False, [{"file": "skills/agentic-system-architect/scripts/loop_auditor.py", "passed": False, "score": 0, "error": "Auditor script not found"}]

    results = []
    all_passed = True
    for agent_file in agent_files:
        rel_path = agent_file.relative_to(repo_root)
        # Run loop auditor with JSON output
        cmd = [sys.executable, str(auditor_path), str(agent_file), "--json"]
        code, stdout, stderr = run_command(cmd)
        
        passed = False
        score = 0
        grade = "UNKNOWN"
        error_msg = ""
        
        if code == 0 and stdout:
            try:
                data = json.loads(stdout)
                score = data.get("score", 0)
                grade = data.get("grade", "UNKNOWN")
                # Enforce min-score of 90 (HARDENED)
                passed = (score >= 90)
                if not passed:
                    all_passed = False
                    error_msg = f"Score {score} ({grade}) is below minimum HARDENED threshold of 90."
            except json.JSONDecodeError:
                all_passed = False
                error_msg = "Failed to parse JSON output from loop_auditor.py"
        else:
            all_passed = False
            error_msg = stderr.strip() or f"loop_auditor.py exited with code {code}"
            
        results.append({
            "file": str(rel_path.as_posix()),
            "passed": passed,
            "score": score,
            "grade": grade,
            "error": error_msg
        })
    return all_passed, results

def check_workflows(repo_root):
    """Run hitl_gate_validator.py on all workflows/*.md files (excluding README.md)."""
    workflows_dir = repo_root / "workflows"
    workflow_files = sorted(workflows_dir.glob("*.md")) if workflows_dir.is_dir() else []
    workflow_files = [w for w in workflow_files if w.name.lower() != "readme.md"]

    # Product plane: validate every workflow in every versioned ecosystem too.
    for eco in iter_ecosystem_dirs(repo_root):
        eco_workflows = eco / "workflows"
        if eco_workflows.is_dir():
            workflow_files.extend(sorted(
                f for f in eco_workflows.glob("*.md") if f.name.lower() != "readme.md"
            ))

    if not workflow_files:
        return True, []

    validator_path = repo_root / "skills" / "agentic-system-architect" / "scripts" / "hitl_gate_validator.py"
    if not validator_path.is_file():
        return False, [{"file": "skills/agentic-system-architect/scripts/hitl_gate_validator.py", "passed": False, "error": "Validator script not found"}]

    results = []
    all_passed = True
    for wf_file in workflow_files:
        rel_path = wf_file.relative_to(repo_root)
        # Run workflow validator with JSON output
        cmd = [sys.executable, str(validator_path), str(wf_file), "--json"]
        code, stdout, stderr = run_command(cmd)
        
        passed = False
        error_msg = ""
        violations = []
        
        if code == 0 and stdout:
            try:
                data = json.loads(stdout)
                passed = (data.get("result") == "PASS")
                violations = data.get("violations", [])
                if not passed:
                    all_passed = False
                    error_msg = "Workflow contains blocking (CRITICAL or HIGH) violations."
            except json.JSONDecodeError:
                all_passed = False
                error_msg = "Failed to parse JSON output from hitl_gate_validator.py"
        else:
            all_passed = False
            error_msg = stderr.strip() or f"hitl_gate_validator.py exited with code {code}"
            
        results.append({
            "file": str(rel_path.as_posix()),
            "passed": passed,
            "violations_count": len(violations),
            "error": error_msg
        })
    return all_passed, results

def print_human_report(py_passed, py_res, agent_passed, agent_res, wf_passed, wf_res):
    """Print a clean ASCII-safe verification report."""
    print("====================================================================")
    print("REPOSITORY QUALITY GATE - VALIDATION REPORT")
    print("====================================================================")
    
    print("\n1. Python Script Compilation")
    print("-" * 68)
    for r in py_res:
        status = "PASS" if r["passed"] else "FAIL"
        print(f"[{status}] {r['file']}")
        if not r["passed"]:
            print(f"       Error: {r['error']}")
            
    print("\n2. Agent Loop Safety Audits (Min Score: 90)")
    print("-" * 68)
    for r in agent_res:
        status = "PASS" if r["passed"] else "FAIL"
        print(f"[{status}] {r['file']} - Score: {r['score']} ({r['grade']})")
        if not r["passed"]:
            print(f"       Error: {r['error']}")
            
    print("\n3. Workflow HITL Gate Validation")
    print("-" * 68)
    if not wf_res:
        print("No workflow configurations found.")
    for r in wf_res:
        status = "PASS" if r["passed"] else "FAIL"
        print(f"[{status}] {r['file']} - Violations: {r['violations_count']}")
        if not r["passed"]:
            print(f"       Error: {r['error']}")
            
    print("=" * 68)
    overall = py_passed and agent_passed and wf_passed
    print("OVERALL RESULT: " + ("PASS" if overall else "FAIL"))
    print("=" * 68)
    return overall

def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="validate_repo.py",
        description="Unified quality gate validator for agentic-config-hub."
    )
    parser.add_argument(
        "--json", action="store_true",
        help="Emit result as machine-readable JSON instead of text."
    )
    args = parser.parse_args(argv)
    
    # Locate repo root (parent of scripts directory)
    repo_root = Path(__file__).resolve().parent.parent
    
    py_passed, py_res = check_python_syntax(repo_root)
    contract_passed, contract_res = check_script_contract(repo_root)
    agent_passed, agent_res = check_agents(repo_root)
    wf_passed, wf_res = check_workflows(repo_root)
    reg_passed, reg_res = check_registration(repo_root)
    spawn_passed, spawn_res = check_spawn_tool(repo_root)

    overall_passed = (py_passed and contract_passed and agent_passed
                      and wf_passed and reg_passed and spawn_passed)

    if args.json:
        report = {
            "passed": overall_passed,
            "script_contract": {
                "passed": contract_passed,
                "results": contract_res
            },
            "python_compilation": {
                "passed": py_passed,
                "results": py_res
            },
            "agent_audits": {
                "passed": agent_passed,
                "results": agent_res
            },
            "workflow_validation": {
                "passed": wf_passed,
                "results": wf_res
            },
            "registration": {
                "passed": reg_passed,
                "results": reg_res
            },
            "spawn_tool": {
                "passed": spawn_passed,
                "results": spawn_res
            }
        }
        print(json.dumps(report, indent=2))
    else:
        print_human_report(py_passed, py_res, agent_passed, agent_res, wf_passed, wf_res)
        print("")
        print("SCRIPT CONTRACT (stdlib / --help / --json / ASCII output)")
        print("-" * 68)
        if "skipped" in contract_res:
            print("[SKIP] %s" % contract_res["skipped"])
        elif "error" in contract_res:
            print("[FAIL] %s" % contract_res["error"])
        else:
            print("Files: %d   Errors: %d   Warnings: %d" % (
                contract_res["files_checked"], contract_res["errors"],
                contract_res["warnings"]))
            for f in contract_res["failing_files"]:
                print("  [FAIL] %s" % f)
            print("[%s] script contract" % ("PASS" if contract_passed else "FAIL"))
        print("")
        print("REGISTRATION (agent_compiler.py --check, no drift)")
        print("-" * 68)
        for r in reg_res:
            print("[%s] %s" % ("PASS" if r["passed"] else "FAIL", r["file"]))
            if not r["passed"]:
                print("       Error: %s" % r["error"])
        print("[%s] registration" % ("PASS" if reg_passed else "FAIL"))
        print("")
        print("SPAWN TOOL (only the orchestrator holds agent_spawn)")
        print("-" * 68)
        for r in spawn_res["agents"]:
            if r["has_agent_spawn"] or not r["passed"]:
                print("[%s] %s holds agent_spawn (role: %s)" % (
                    "PASS" if r["passed"] else "FAIL", r["file"], r["role"]))
                if not r["passed"]:
                    print("       Error: %s" % r["error"])
        print("Holders: %s" % (", ".join(spawn_res["holders"]) or "none"))
        if spawn_res["error"]:
            print("       Error: %s" % spawn_res["error"])
        print("[%s] spawn tool" % ("PASS" if spawn_passed else "FAIL"))
        print("")
        print("OVERALL (incl. script contract): %s" % (
            "PASS" if overall_passed else "FAIL"))

    return 0 if overall_passed else 1

if __name__ == "__main__":
    sys.exit(main())
