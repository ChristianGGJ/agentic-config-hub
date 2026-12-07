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
6. Upstream agentic standard conformance (design_package_validator.py +
   design_package_compiler.py --check).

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


def _ascii(value):
    """Return an ASCII-safe representation for cp1252-safe output."""
    return str(value).encode("ascii", "replace").decode("ascii")


def _parse_json_report(stdout, tool_name):
    """Parse JSON dict from a child tool's stdout, or return (None, error)."""
    try:
        data = json.loads(stdout)
    except (ValueError, TypeError):
        return None, "%s produced no parseable JSON" % tool_name
    if not isinstance(data, dict):
        return None, "%s JSON output must be an object" % tool_name
    return data, ""


def _has_valid_sha256(value):
    """Return True if value is a 64-character lowercase hex SHA-256 digest."""
    return isinstance(value, str) and bool(re.fullmatch(r"[0-9a-f]{64}", value))


def _check_upstream_predev_bench(predev_bench_path, repo_root):
    """Verify scripts/predev_bench.py runs cleanly on upstream-ai-standard or --help."""
    engagement_dir = repo_root / "planning" / "upstream-ai-standard"
    if engagement_dir.is_dir():
        target = "planning/upstream-ai-standard"
        mode = "json"
        cmd = [sys.executable, str(predev_bench_path), str(engagement_dir), "--json"]
        code, stdout, stderr = run_command(cmd)
        if code != 0:
            err_msg = "predev_bench.py exited %d on %s: %s" % (
                code, target, _ascii(stderr.strip() or stdout.strip())[-300:]
            )
            return False, {"mode": mode, "target": target, "passed": False, "error": err_msg}, err_msg
        report, parse_err = _parse_json_report(stdout, "predev_bench.py")
        if parse_err:
            return False, {"mode": mode, "target": target, "passed": False, "error": parse_err}, parse_err
        if (report.get("tool") != "predev_bench"
                or not isinstance(report.get("metrics"), dict)
                or not report.get("metrics")):
            err_msg = "predev_bench.py JSON report missing tool/metrics on %s" % target
            return False, {"mode": mode, "target": target, "passed": False, "error": err_msg}, err_msg
        return True, {"mode": mode, "target": target, "passed": True, "error": ""}, ""

    target = "--help"
    mode = "help"
    cmd = [sys.executable, str(predev_bench_path), "--help"]
    code, stdout, stderr = run_command(cmd)
    if code != 0 or "--json" not in stdout:
        err_msg = "predev_bench.py --help failed (exit %d): %s" % (
            code, _ascii(stderr.strip() or stdout.strip())[-300:]
        )
        return False, {"mode": mode, "target": target, "passed": False, "error": err_msg}, err_msg
    return True, {"mode": mode, "target": target, "passed": True, "error": ""}, ""


def _validate_upstream_valid_fixtures(
    valid_fixtures, parsed_cache, validator_path, profile_path, repo_root
):
    """Run design_package_validator.py --strict on every valid/*.json fixture."""
    all_ok = True
    results = []
    errors = []
    for fixture in valid_fixtures:
        rel = _ascii(fixture.relative_to(repo_root).as_posix())
        if fixture not in parsed_cache:
            err_msg = "Skipped validation on %s due to JSON parse error" % rel
            all_ok = False
            errors.append(err_msg)
            results.append({"file": rel, "passed": False, "error": err_msg})
            continue

        cmd = [
            sys.executable, str(validator_path), str(fixture),
            "--profile", str(profile_path), "--strict", "--json",
        ]
        code, stdout, stderr = run_command(cmd)
        report, parse_err = _parse_json_report(stdout, "design_package_validator.py")
        err_msg = ""
        if code != 0:
            err_msg = "Validator exited %d on valid fixture %s: %s" % (
                code, rel, _ascii(stderr.strip() or stdout.strip())[-300:]
            )
        elif parse_err:
            err_msg = "%s on %s" % (parse_err, rel)
        elif report.get("passed") is not True or report.get("errors"):
            err_msg = "Validator report did not pass cleanly on %s" % rel
        elif not _has_valid_sha256(report.get("profile_sha256")):
            err_msg = "Validator report missing 64-hex profile_sha256 on %s" % rel

        passed = not err_msg
        if not passed:
            all_ok = False
            errors.append(err_msg)
        results.append({"file": rel, "passed": passed, "error": err_msg})
    return all_ok, results, errors


def _validate_upstream_invalid_fixtures(
    invalid_fixtures, parsed_cache, validator_path, profile_path, repo_root
):
    """Run design_package_validator.py --strict on every invalid/*.json fixture."""
    all_ok = True
    results = []
    errors = []
    for fixture in invalid_fixtures:
        rel = _ascii(fixture.relative_to(repo_root).as_posix())
        payload = parsed_cache.get(fixture)
        if not isinstance(payload, dict):
            err_msg = "Invalid fixture %s must parse to a JSON object" % rel
            all_ok = False
            errors.append(err_msg)
            results.append({
                "file": rel,
                "passed": False,
                "expected_errors": [],
                "actual_errors": [],
                "error": err_msg,
            })
            continue

        expected_raw = payload.get("expected_errors")
        if (not isinstance(expected_raw, list) or not expected_raw
                or not all(isinstance(c, str) and c for c in expected_raw)):
            err_msg = (
                "Invalid fixture %s missing non-empty string list 'expected_errors'" % rel
            )
            all_ok = False
            errors.append(err_msg)
            results.append({
                "file": rel,
                "passed": False,
                "expected_errors": [],
                "actual_errors": [],
                "error": err_msg,
            })
            continue

        expected_codes = sorted(set(_ascii(c) for c in expected_raw))
        cmd = [
            sys.executable, str(validator_path), str(fixture),
            "--profile", str(profile_path), "--strict", "--json",
        ]
        code, stdout, _stderr = run_command(cmd)
        report, parse_err = _parse_json_report(stdout, "design_package_validator.py")
        actual_codes = []
        err_msg = ""

        if parse_err:
            err_msg = "%s on %s (exit %d)" % (parse_err, rel, code)
        else:
            raw_errors = report.get("errors")
            if not isinstance(raw_errors, list):
                err_msg = "Validator report missing 'errors' list on %s" % rel
            else:
                actual_codes = sorted(set(
                    _ascii(item.get("code"))
                    for item in raw_errors
                    if isinstance(item, dict) and isinstance(item.get("code"), str)
                ))
                if code != 1:
                    err_msg = "Invalid fixture %s exited %d (expected 1); actual=%s" % (
                        rel, code, actual_codes
                    )
                elif report.get("passed") is not False:
                    err_msg = "Invalid fixture %s reported passed=true" % rel
                elif set(actual_codes) != set(expected_codes):
                    err_msg = "Error code mismatch on %s: expected=%s actual=%s" % (
                        rel, expected_codes, actual_codes
                    )
                elif not _has_valid_sha256(report.get("profile_sha256")):
                    err_msg = "Validator report missing 64-hex profile_sha256 on %s" % rel

        passed = not err_msg
        if not passed:
            all_ok = False
            errors.append(err_msg)
        results.append({
            "file": rel,
            "passed": passed,
            "expected_errors": expected_codes,
            "actual_errors": actual_codes,
            "error": err_msg,
        })
    return all_ok, results, errors


def _round_trip_upstream_compiler(
    valid_fixtures, parsed_cache, compiler_path, profile_path, repo_root
):
    """Compile every valid/*.json fixture to a temp dir and verify --check == 0."""
    all_ok = True
    results = []
    errors = []
    for fixture in valid_fixtures:
        rel = _ascii(fixture.relative_to(repo_root).as_posix())
        if fixture not in parsed_cache:
            err_msg = "Skipped compiler round-trip on %s due to JSON parse error" % rel
            all_ok = False
            errors.append(err_msg)
            results.append({
                "file": rel,
                "adapter": "consede-erp",
                "passed": False,
                "files_written": 0,
                "files_checked": 0,
                "error": err_msg,
            })
            continue

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            out_dir = tmp_path / "compiled"
            compile_cmd = [
                sys.executable, str(compiler_path), str(fixture),
                "--out", str(out_dir),
                "--adapter", "consede-erp",
                "--profile", str(profile_path),
                "--json",
            ]
            c_code, c_stdout, c_stderr = run_command(compile_cmd)
            c_report, c_parse_err = _parse_json_report(
                c_stdout, "design_package_compiler.py"
            )
            err_msg = ""
            files_written = 0
            files_checked = 0

            if c_code != 0:
                err_msg = "Compiler exited %d on %s: %s" % (
                    c_code, rel, _ascii(c_stderr.strip() or c_stdout.strip())[-300:]
                )
            elif c_parse_err:
                err_msg = "%s on %s" % (c_parse_err, rel)
            elif c_report.get("passed") is not True:
                err_msg = "Compiler reported passed=false on %s" % rel
            else:
                written_list = c_report.get("files_written", [])
                files_written = len(written_list) if isinstance(written_list, list) else 0
                if files_written == 0:
                    err_msg = "Compiler wrote 0 files on %s" % rel

            if not err_msg:
                forbidden_disk = (
                    (out_dir / "agentic" / "specs").exists()
                    or (tmp_path / "agentic" / "specs").exists()
                    or (repo_root / "agentic" / "specs").exists()
                    or (out_dir.is_dir() and any(
                        "agentic/specs" in p.relative_to(out_dir).as_posix()
                        for p in out_dir.rglob("*")
                    ))
                )
                forbidden_listed = any(
                    isinstance(item, str)
                    and "agentic/specs" in item.replace("\\", "/")
                    for item in c_report.get("files_written", [])
                )
                if forbidden_disk or forbidden_listed:
                    err_msg = (
                        "Compiler violated boundary on %s: agentic/specs/ was created" % rel
                    )

            if not err_msg:
                check_cmd = [
                    sys.executable, str(compiler_path), str(fixture),
                    "--out", str(out_dir),
                    "--adapter", "consede-erp",
                    "--profile", str(profile_path),
                    "--check",
                    "--json",
                ]
                k_code, k_stdout, k_stderr = run_command(check_cmd)
                k_report, k_parse_err = _parse_json_report(
                    k_stdout, "design_package_compiler.py --check"
                )
                if k_code != 0:
                    err_msg = "Compiler --check exited %d on %s: %s" % (
                        k_code, rel, _ascii(k_stderr.strip() or k_stdout.strip())[-300:]
                    )
                elif k_parse_err:
                    err_msg = "%s on %s" % (k_parse_err, rel)
                elif k_report.get("passed") is not True or k_report.get("mismatches"):
                    err_msg = "Compiler --check detected drift/mismatch on %s" % rel
                else:
                    checked_list = k_report.get("files_checked", [])
                    files_checked = (
                        len(checked_list) if isinstance(checked_list, list) else 0
                    )
                    if files_checked == 0:
                        err_msg = "Compiler --check checked 0 files on %s" % rel

            passed = not err_msg
            if not passed:
                all_ok = False
                errors.append(err_msg)
            results.append({
                "file": rel,
                "adapter": "consede-erp",
                "passed": passed,
                "files_written": files_written,
                "files_checked": files_checked,
                "error": err_msg,
            })
    return all_ok, results, errors


def check_upstream_standard(repo_root):
    """Validate upstream-agentic-standard conformance suite and compiler round-trip.

    Fails closed when the conformance tree, profile, scripts, or valid/invalid
    fixture sets are missing or empty, when any JSON file under schemas/,
    profiles/, or tests/ is malformed, when any valid fixture fails strict
    validation or compiler --check round-trip (or creates agentic/specs/), or
    when any invalid fixture's emitted error codes fail to match expected_errors.
    """
    repo_root = Path(repo_root)
    conf_dir = repo_root / "standards" / "upstream-agentic-standard" / "conformance"
    profile_path = conf_dir / "profiles" / "enterprise-erp.json"
    validator_path = repo_root / "scripts" / "design_package_validator.py"
    compiler_path = repo_root / "scripts" / "design_package_compiler.py"
    predev_bench_path = repo_root / "scripts" / "predev_bench.py"
    valid_dir = conf_dir / "tests" / "valid"
    invalid_dir = conf_dir / "tests" / "invalid"

    details = {
        "conformance_dir": "standards/upstream-agentic-standard/conformance",
        "profile": "standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json",
        "json_files_parsed": 0,
        "valid_fixtures": [],
        "invalid_fixtures": [],
        "compiler_round_trips": [],
        "predev_bench": {},
        "errors": [],
        "error": "",
    }

    prereq_errors = []
    if not conf_dir.is_dir():
        prereq_errors.append(
            "Missing conformance directory: standards/upstream-agentic-standard/conformance/"
        )
    if not profile_path.is_file():
        prereq_errors.append(
            "Missing profile: standards/upstream-agentic-standard/conformance/profiles/enterprise-erp.json"
        )
    if not validator_path.is_file():
        prereq_errors.append("Missing validator script: scripts/design_package_validator.py")
    if not compiler_path.is_file():
        prereq_errors.append("Missing compiler script: scripts/design_package_compiler.py")
    if not predev_bench_path.is_file():
        prereq_errors.append("Missing predev_bench script: scripts/predev_bench.py")

    valid_fixtures = sorted(valid_dir.glob("*.json")) if valid_dir.is_dir() else []
    invalid_fixtures = sorted(invalid_dir.glob("*.json")) if invalid_dir.is_dir() else []

    if conf_dir.is_dir():
        if not valid_dir.is_dir() or not valid_fixtures:
            prereq_errors.append(
                "Zero .json fixtures in standards/upstream-agentic-standard/conformance/tests/valid/"
            )
        if not invalid_dir.is_dir() or not invalid_fixtures:
            prereq_errors.append(
                "Zero .json fixtures in standards/upstream-agentic-standard/conformance/tests/invalid/"
            )

    if prereq_errors:
        details["errors"] = prereq_errors
        details["error"] = "; ".join(prereq_errors)
        return False, details

    all_passed = True
    errors = []
    parsed_cache = {}
    seen_json = set()

    for sub_name in ("schemas", "profiles", "tests"):
        sub_dir = conf_dir / sub_name
        if not sub_dir.is_dir():
            continue
        for json_file in sorted(sub_dir.rglob("*.json")):
            if json_file in seen_json:
                continue
            seen_json.add(json_file)
            rel = _ascii(json_file.relative_to(repo_root).as_posix())
            try:
                parsed = json.loads(json_file.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError, ValueError) as exc:
                all_passed = False
                errors.append("Malformed JSON in %s: %s" % (rel, _ascii(exc)))
                continue
            if json_file == profile_path and not isinstance(parsed, dict):
                all_passed = False
                errors.append("Profile %s must parse to a JSON object" % rel)
                continue
            parsed_cache[json_file] = parsed
            details["json_files_parsed"] += 1

    valid_ok, valid_res, valid_errs = _validate_upstream_valid_fixtures(
        valid_fixtures, parsed_cache, validator_path, profile_path, repo_root
    )
    invalid_ok, invalid_res, invalid_errs = _validate_upstream_invalid_fixtures(
        invalid_fixtures, parsed_cache, validator_path, profile_path, repo_root
    )
    round_ok, round_res, round_errs = _round_trip_upstream_compiler(
        valid_fixtures, parsed_cache, compiler_path, profile_path, repo_root
    )
    bench_ok, bench_res, bench_err = _check_upstream_predev_bench(
        predev_bench_path, repo_root
    )

    all_passed = all_passed and valid_ok and invalid_ok and round_ok and bench_ok
    errors.extend(valid_errs)
    errors.extend(invalid_errs)
    errors.extend(round_errs)
    if bench_err:
        errors.append(bench_err)

    details["valid_fixtures"] = valid_res
    details["invalid_fixtures"] = invalid_res
    details["compiler_round_trips"] = round_res
    details["predev_bench"] = bench_res
    details["errors"] = errors
    details["error"] = "; ".join(errors) if errors else ""
    return all_passed, details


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
    upstream_passed, upstream_res = check_upstream_standard(repo_root)

    overall_passed = (py_passed and contract_passed and agent_passed
                      and wf_passed and reg_passed and spawn_passed
                      and upstream_passed)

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
            },
            "upstream_standard": {
                "passed": upstream_passed,
                "results": upstream_res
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
        _print_upstream_standard_section(upstream_passed, upstream_res)
        print("")
        print("OVERALL (incl. script contract): %s" % (
            "PASS" if overall_passed else "FAIL"))

    return 0 if overall_passed else 1


def _print_upstream_standard_section(upstream_passed, upstream_res):
    """Print ASCII summary for the upstream-agentic-standard conformance gate."""
    print("UPSTREAM STANDARD (schemas / conformance fixtures / compiler --check)")
    print("-" * 68)
    valid_items = upstream_res.get("valid_fixtures", [])
    invalid_items = upstream_res.get("invalid_fixtures", [])
    round_items = upstream_res.get("compiler_round_trips", [])
    if upstream_res.get("error") and not (valid_items or invalid_items or round_items):
        print("[FAIL] %s" % _ascii(upstream_res["error"]))
    else:
        print("JSON parsed: %d   Valid: %d   Invalid: %d   Round-trips: %d" % (
            upstream_res.get("json_files_parsed", 0),
            len(valid_items),
            len(invalid_items),
            len(round_items),
        ))
        reported_errors = set()
        for item in valid_items:
            print("[%s] valid: %s" % (
                "PASS" if item["passed"] else "FAIL", _ascii(item["file"])))
            if not item["passed"] and item.get("error"):
                reported_errors.add(item["error"])
                print("       Error: %s" % _ascii(item["error"]))
        for item in invalid_items:
            print("[%s] invalid: %s (expected=%s)" % (
                "PASS" if item["passed"] else "FAIL",
                _ascii(item["file"]),
                _ascii(",".join(item.get("expected_errors", [])))))
            if not item["passed"] and item.get("error"):
                reported_errors.add(item["error"])
                print("       Error: %s" % _ascii(item["error"]))
        for item in round_items:
            print("[%s] round-trip (%s): %s" % (
                "PASS" if item["passed"] else "FAIL",
                _ascii(item.get("adapter", "consede-erp")),
                _ascii(item["file"])))
            if not item["passed"] and item.get("error"):
                reported_errors.add(item["error"])
                print("       Error: %s" % _ascii(item["error"]))
        bench = upstream_res.get("predev_bench")
        if isinstance(bench, dict) and bench:
            print("[%s] predev_bench (%s): %s" % (
                "PASS" if bench.get("passed") else "FAIL",
                _ascii(bench.get("mode", "")),
                _ascii(bench.get("target", ""))))
            if not bench.get("passed") and bench.get("error"):
                reported_errors.add(bench["error"])
                print("       Error: %s" % _ascii(bench["error"]))
        for err in upstream_res.get("errors", []):
            if err not in reported_errors:
                print("  [FAIL] %s" % _ascii(err))
    print("[%s] upstream standard" % ("PASS" if upstream_passed else "FAIL"))

if __name__ == "__main__":
    sys.exit(main())
