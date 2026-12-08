#!/usr/bin/env python3
"""Unit tests for scripts/design_package_compiler.py."""

import copy
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

SCRIPT_CONTRACT_EXEMPT = {
    "C2": "unittest module, not a CLI tool",
    "C3": "unittest module, not a CLI tool",
}

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(REPO_ROOT, "scripts")
if SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, SCRIPTS_DIR)

import design_package_compiler  # noqa: E402

COMPILER_PATH = os.path.join(SCRIPTS_DIR, "design_package_compiler.py")
CONF_ROOT = os.path.join(
    REPO_ROOT, "standards", "upstream-agentic-standard", "conformance"
)
PROFILE_PATH = os.path.join(CONF_ROOT, "profiles", "enterprise-erp.json")
VALID_FIXTURE = os.path.join(
    CONF_ROOT, "tests", "valid", "coni-minimal-design-package.json"
)
INVALID_BLOCKING_FIXTURE = os.path.join(
    CONF_ROOT, "tests", "invalid", "blocking-open-question.json"
)

SHA256_HEX_RE = re.compile(r"^[0-9a-f]{64}$")


def _file_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def _file_text(path):
    return _file_bytes(path).decode("utf-8")


def _sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _load_json(path):
    return json.loads(_file_text(path))


def _collect_relative_files(root_dir):
    found = {}
    for current, dirs, names in os.walk(root_dir):
        dirs.sort()
        for name in sorted(names):
            full = os.path.join(current, name)
            rel = os.path.relpath(full, root_dir).replace("\\", "/")
            found[rel] = _file_bytes(full)
    return dict(sorted(found.items()))


def _run_compiler(args):
    cmd = [sys.executable, COMPILER_PATH] + list(args)
    return subprocess.run(
        cmd,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class TestDesignPackageCompilerCLI(unittest.TestCase):
    """CLI contract, deterministic emission, adapter views, and --check oracle."""

    def test_help_flag_ascii(self):
        proc = _run_compiler(["--help"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(all(ord(ch) < 128 for ch in proc.stdout))
        for flag in ("--out", "--adapter", "--profile", "--check", "--json"):
            self.assertIn(flag, proc.stdout)

    def test_missing_inputs_exit_nonzero(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            missing_pkg = os.path.join(tmpdir, "does-not-exist.json")
            proc_pkg = _run_compiler([missing_pkg, "--out", tmpdir, "--json"])
            self.assertEqual(proc_pkg.returncode, 2)
            self.assertTrue(all(ord(ch) < 128 for ch in proc_pkg.stdout + proc_pkg.stderr))

            missing_prof = os.path.join(tmpdir, "missing-profile.json")
            proc_prof = _run_compiler([
                VALID_FIXTURE,
                "--out",
                tmpdir,
                "--profile",
                missing_prof,
                "--json",
            ])
            self.assertEqual(proc_prof.returncode, 2)

            proc_no_out = _run_compiler([VALID_FIXTURE])
            self.assertEqual(proc_no_out.returncode, 2)

    def test_compile_consede_erp_outputs_clean_business_and_mermaid_views(self):
        profile = _load_json(PROFILE_PATH)
        forbidden_regexes = [re.compile(p) for p in profile["pbi_forbidden_patterns"]]
        prose_forbidden_regexes = [
            re.compile(p) for p in profile.get("pbi_prose_forbidden_patterns", [])
        ]
        self.assertGreater(len(prose_forbidden_regexes), 0)

        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = os.path.join(tmpdir, "compiled")
            proc = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--json",
            ])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertTrue(all(ord(ch) < 128 for ch in proc.stdout))
            payload = json.loads(proc.stdout)
            self.assertTrue(payload["passed"])
            self.assertEqual(payload["mode"], "compile")
            self.assertEqual(payload["adapter"], "consede-erp")
            self.assertEqual(payload["package_id"], "DP-CONI-001")
            self.assertEqual(
                payload["package_sha256"], _sha256_bytes(_file_bytes(VALID_FIXTURE))
            )
            self.assertEqual(
                payload["profile_sha256"], _sha256_bytes(_file_bytes(PROFILE_PATH))
            )

            expected_paths = {
                "adr-drafts/ADR-CONI-001.md",
                "adr-drafts/INDEX.md",
                "ado-briefs/INDEX.md",
                "ado-briefs/PBI-CONI-01.md",
                "ado-briefs/SL-001-tasks.md",
                "business-review.md",
                "compile-manifest.json",
                "implementation-plan.md",
                "slice-acceptance-checklist.md",
                "technical-review.md",
            }
            actual_files = _collect_relative_files(out_dir)
            self.assertEqual(set(actual_files.keys()), expected_paths)

            # Assert agentic/specs is never created inside or relative to output.
            self.assertFalse(os.path.exists(os.path.join(out_dir, "agentic", "specs")))
            self.assertFalse(
                any("agentic/specs" in rel for rel in actual_files.keys())
            )

            # Every Markdown file carries DO NOT HAND-EDIT banner.
            for rel, raw in actual_files.items():
                if rel.endswith(".md"):
                    text = raw.decode("utf-8")
                    self.assertIn(
                        "DO NOT HAND-EDIT",
                        text,
                        "Missing DO NOT HAND-EDIT banner in %s" % rel,
                    )

            # Business review preserves verbatim L1 intent and has zero technical leaks.
            biz = actual_files["business-review.md"].decode("utf-8")
            self.assertIn(
                "Model income reconciliation matching bank credit movements against issued invoices with audited reversal and multi-tenant isolation.",
                biz,
            )
            self.assertIn("REQ-001", biz)
            self.assertIn("BR-001", biz)
            self.assertIn("FL-001", biz)
            self.assertIn("PBI-CONI-01", biz)
            self.assertIn("HS-001", biz)
            self.assertIn("EXP-001", biz)
            for rx in forbidden_regexes:
                self.assertIsNone(
                    rx.search(biz),
                    "Forbidden technical token matched %s in business-review.md"
                    % rx.pattern,
                )

            # Business PBI brief stays clean of forbidden technical patterns.
            pbi_text = actual_files["ado-briefs/PBI-CONI-01.md"].decode("utf-8")
            self.assertIn("Treasury Analyst", pbi_text)
            self.assertIn("- **Origen:** gathered (L1 2026-12-07)", pbi_text)
            self.assertIn("scripts/design_package_compiler.py", pbi_text)
            self.assertIn("L1", pbi_text)
            self.assertIn("BR-001", pbi_text)
            self.assertIn("AC-001", pbi_text)
            for rx in forbidden_regexes + prose_forbidden_regexes:
                self.assertIsNone(
                    rx.search(pbi_text),
                    "Forbidden technical token matched %s in PBI brief" % rx.pattern,
                )

            # Technical task brief carries slice execution context without emitting specs.
            task_text = actual_files["ado-briefs/SL-001-tasks.md"].decode("utf-8")
            self.assertIn("SL-001", task_text)
            self.assertIn("OP-CONI-CONFIRM", task_text)
            self.assertIn("ENT-RECON", task_text)
            self.assertIn("consede-erp", task_text)

            # Technical review includes Mermaid stateDiagram-v2, erDiagram, ownership, contracts, closure.
            tech = actual_files["technical-review.md"].decode("utf-8")
            self.assertIn("stateDiagram-v2", tech)
            self.assertIn("erDiagram", tech)
            self.assertIn("Draft --> Confirmed", tech)
            self.assertIn("IncomeReconciliation", tech)
            self.assertIn("Reconciliations", tech)
            self.assertIn("Confirm-Reconciliation", tech)
            self.assertIn("OP-CONI-CONFIRM", tech)
            self.assertIn("EVT-001", tech)
            self.assertIn("UI-CONI-WORKBENCH", tech)
            self.assertIn(
                "tests/Erp.Application.Tests/Features/Reconciliations/ConfirmTests.cs",
                tech,
            )

            # Implementation plan & A# checklist link slices, domain, ACs, negative transition AC.
            impl = actual_files["implementation-plan.md"].decode("utf-8")
            self.assertIn("SL-001", impl)
            self.assertIn("Reconciliations", impl)
            self.assertIn("AC-003", impl)
            self.assertIn("illegal_transition", impl)
            self.assertIn("consede-erp", impl)

            checklist = actual_files["slice-acceptance-checklist.md"].decode("utf-8")
            self.assertIn("A1", checklist)
            self.assertIn("REQ-001", checklist)
            self.assertIn("BR-001", checklist)
            self.assertIn("INV-001", checklist)
            self.assertIn("AC-001", checklist)
            self.assertIn("AC-003", checklist)

            # Manifest integrity.
            manifest = json.loads(actual_files["compile-manifest.json"].decode("utf-8"))
            self.assertEqual(
                manifest["package_sha256"], _sha256_bytes(_file_bytes(VALID_FIXTURE))
            )
            self.assertEqual(
                manifest["profile_sha256"], _sha256_bytes(_file_bytes(PROFILE_PATH))
            )
            self.assertEqual(manifest["adapter"], "consede-erp")
            manifest_files = manifest["files"]
            self.assertEqual(
                list(manifest_files.keys()), sorted(manifest_files.keys())
            )
            for rel, digest in manifest_files.items():
                self.assertRegex(digest, SHA256_HEX_RE)
                self.assertIn(rel, actual_files)
                self.assertEqual(digest, _sha256_bytes(actual_files[rel]))

    def test_compile_generic_adapter_without_profile(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = os.path.join(tmpdir, "generic")
            proc = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "generic",
                "--json",
            ])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertTrue(payload["passed"])
            self.assertEqual(payload["adapter"], "generic")
            self.assertIsNone(payload["profile_sha256"])

            manifest = _load_json(os.path.join(out_dir, "compile-manifest.json"))
            self.assertEqual(manifest["adapter"], "generic")
            self.assertIsNone(manifest["profile_sha256"])
            self.assertFalse(os.path.exists(os.path.join(out_dir, "agentic", "specs")))

            check_proc = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "generic",
                "--json",
            ])
            # Re-run --check explicitly.
            self.assertEqual(check_proc.returncode, 0)
            verify_proc = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "generic",
                "--check",
                "--json",
            ])
            self.assertEqual(verify_proc.returncode, 0, verify_proc.stdout)
            verify_json = json.loads(verify_proc.stdout)
            self.assertTrue(verify_json["passed"])

    def test_deterministic_identical_bytes_two_runs(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            dir_a = os.path.join(tmpdir, "run_a")
            dir_b = os.path.join(tmpdir, "run_b")
            for target in (dir_a, dir_b):
                proc = _run_compiler([
                    VALID_FIXTURE,
                    "--out",
                    target,
                    "--adapter",
                    "consede-erp",
                    "--profile",
                    PROFILE_PATH,
                    "--json",
                ])
                self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

            files_a = _collect_relative_files(dir_a)
            files_b = _collect_relative_files(dir_b)
            self.assertEqual(list(files_a.keys()), list(files_b.keys()))
            for rel in files_a:
                self.assertEqual(
                    files_a[rel],
                    files_b[rel],
                    "Non-deterministic bytes detected in %s" % rel,
                )

    def test_check_tamper_missing_and_foreign_detection(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = os.path.join(tmpdir, "out")
            compile_proc = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--json",
            ])
            self.assertEqual(compile_proc.returncode, 0, compile_proc.stdout)

            # Unmodified passes --check.
            ok_proc = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--check",
                "--json",
            ])
            self.assertEqual(ok_proc.returncode, 0, ok_proc.stdout)
            ok_json = json.loads(ok_proc.stdout)
            self.assertTrue(ok_json["passed"])
            self.assertEqual(ok_json["mismatches"], [])

            # 1. Tamper a compiled Markdown file.
            biz_path = os.path.join(out_dir, "business-review.md")
            original_biz = _file_bytes(biz_path)
            with open(biz_path, "wb") as handle:
                handle.write(original_biz + b"\nManual edit note\n")
            stale_proc = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--check",
                "--json",
            ])
            self.assertEqual(stale_proc.returncode, 1)
            stale_json = json.loads(stale_proc.stdout)
            self.assertFalse(stale_json["passed"])
            self.assertTrue(
                any(
                    item["code"] == "E-OUTPUT-STALE"
                    and item["path"] == "business-review.md"
                    for item in stale_json["mismatches"]
                )
            )
            with open(biz_path, "wb") as handle:
                handle.write(original_biz)

            # 2. Tamper compile-manifest.json.
            manifest_path = os.path.join(out_dir, "compile-manifest.json")
            original_manifest = _file_bytes(manifest_path)
            tampered_manifest = json.loads(original_manifest.decode("utf-8"))
            tampered_manifest["files"]["business-review.md"] = "0" * 64
            with open(manifest_path, "wb") as handle:
                handle.write(
                    (json.dumps(tampered_manifest, indent=2, sort_keys=True) + "\n").encode(
                        "utf-8"
                    )
                )
            man_proc = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--check",
                "--json",
            ])
            self.assertEqual(man_proc.returncode, 1)
            man_json = json.loads(man_proc.stdout)
            self.assertTrue(
                any(
                    item["code"] == "E-OUTPUT-STALE"
                    and item["path"] == "compile-manifest.json"
                    for item in man_json["mismatches"]
                )
            )
            with open(manifest_path, "wb") as handle:
                handle.write(original_manifest)

            # 3. Delete a compiled file.
            checklist_path = os.path.join(out_dir, "slice-acceptance-checklist.md")
            original_checklist = _file_bytes(checklist_path)
            os.remove(checklist_path)
            miss_proc = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--check",
            ])
            self.assertEqual(miss_proc.returncode, 1)
            self.assertTrue(all(ord(ch) < 128 for ch in miss_proc.stdout))
            self.assertIn("E-OUTPUT-MISSING", miss_proc.stdout)
            with open(checklist_path, "wb") as handle:
                handle.write(original_checklist)

            # 4. Inject a foreign file inside --out.
            foreign_dir = os.path.join(out_dir, "agentic", "specs")
            os.makedirs(foreign_dir, exist_ok=True)
            with open(os.path.join(foreign_dir, "HUB-BAD.md"), "wb") as handle:
                handle.write(b"# Unauthorized spec\n")
            for_proc = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--check",
                "--json",
            ])
            self.assertEqual(for_proc.returncode, 1)
            for_json = json.loads(for_proc.stdout)
            self.assertTrue(
                any(
                    item["code"] == "E-OUTPUT-FOREIGN"
                    and item["path"] == "agentic/specs/HUB-BAD.md"
                    for item in for_json["mismatches"]
                )
            )

    def test_refuses_invalid_package_without_emitting_files(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            out_dir = os.path.join(tmpdir, "refused")
            proc = _run_compiler([
                INVALID_BLOCKING_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--json",
            ])
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            self.assertTrue(all(ord(ch) < 128 for ch in proc.stdout))
            report = json.loads(proc.stdout)
            self.assertFalse(report["passed"])
            codes = {err["code"] for err in report["errors"]}
            self.assertEqual(
                codes, {"BLOCKING_OPEN_QUESTION", "UNCONFIRMED_BUSINESS_FLOW"}
            )
            self.assertFalse(os.path.exists(out_dir))

    def test_slice_dag_ordering_and_empty_adr_index(self):
        base = _load_json(VALID_FIXTURE)
        pkg = copy.deepcopy(base)
        pkg["adrs"] = []
        slice_one = copy.deepcopy(pkg["slices"][0])
        slice_one["id"] = "SL-001"
        slice_one["title"] = "Dependent Slice Alpha"
        slice_one["depends_on"] = ["SL-002"]
        slice_one["adr_ids"] = []

        slice_two = copy.deepcopy(pkg["slices"][0])
        slice_two["id"] = "SL-002"
        slice_two["title"] = "Foundation Slice Beta"
        slice_two["depends_on"] = []
        slice_two["adr_ids"] = []

        # Place dependent slice first in input JSON to verify DAG sorting.
        pkg["slices"] = [slice_one, slice_two]

        with tempfile.TemporaryDirectory() as tmpdir:
            pkg_path = os.path.join(tmpdir, "multi-slice.json")
            out_dir = os.path.join(tmpdir, "out")
            with open(pkg_path, "w", encoding="utf-8", newline="\n") as handle:
                json.dump(pkg, handle, indent=2)

            proc = _run_compiler([
                pkg_path,
                "--out",
                out_dir,
                "--adapter",
                "generic",
                "--profile",
                PROFILE_PATH,
                "--json",
            ])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)

            impl = _file_text(os.path.join(out_dir, "implementation-plan.md"))
            pos_sl002 = impl.index("SL-002")
            pos_sl001 = impl.index("SL-001")
            self.assertLess(pos_sl002, pos_sl001)

            adr_index = _file_text(os.path.join(out_dir, "adr-drafts", "INDEX.md"))
            self.assertIn("DO NOT HAND-EDIT", adr_index)
            self.assertIn("No ADRs declared", adr_index)

    def test_compiled_pbi_brief_origen_detail_and_hub_banner(self):
        base = _load_json(VALID_FIXTURE)
        pkg = copy.deepcopy(base)
        pkg["business_flows"][0]["origen_detail"] = "  workshop\t  Treasury   2026-12-07  "

        with tempfile.TemporaryDirectory() as tmpdir:
            pkg_path = os.path.join(tmpdir, "pkg.json")
            out_dir = os.path.join(tmpdir, "compiled")
            with open(pkg_path, "w", encoding="utf-8", newline="\n") as handle:
                json.dump(pkg, handle, indent=2)

            proc = _run_compiler([
                pkg_path,
                "--out",
                out_dir,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--json",
            ])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            pbi_text = _file_text(os.path.join(out_dir, "ado-briefs", "PBI-CONI-01.md"))
            self.assertIn("- **Origen:** gathered (workshop Treasury 2026-12-07)", pbi_text)
            self.assertIn("scripts/design_package_compiler.py", pbi_text)
            self.assertNotIn("agentic/tools/design_package_compiler.py", pbi_text)

            chk = _run_compiler([
                pkg_path,
                "--out",
                out_dir,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--check",
                "--json",
            ])
            self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)
            self.assertTrue(json.loads(chk.stdout)["passed"])

        # Direct build_compiled_outputs also collapses embedded newlines/CRs cleanly.
        pkg_nl = copy.deepcopy(base)
        pkg_nl["business_flows"][0]["origen_detail"] = "workshop\r\n  Treasury\t2026-12-07"
        byte_files, _ = design_package_compiler.build_compiled_outputs(
            pkg=pkg_nl,
            package_sha256="0" * 64,
            profile_name="enterprise-erp",
            profile_sha256="1" * 64,
            adapter="consede-erp",
        )
        direct_pbi = byte_files["ado-briefs/PBI-CONI-01.md"].decode("utf-8")
        self.assertIn("- **Origen:** gathered (workshop Treasury 2026-12-07)", direct_pbi)

    def test_multi_root_er_mermaid_routes_contexts_to_matching_root(self):
        base = _load_json(VALID_FIXTURE)
        pkg = copy.deepcopy(base)
        expense_ent = copy.deepcopy(pkg["domain_data_model"]["entities"][0])
        expense_ent["id"] = "ENT-CONE-ROOT"
        expense_ent["name"] = "ExpenseReconciliation"
        expense_ent["write_owner"] = "Reconciliations.CONE"
        expense_ent["mutable_fields"] = [
            {"field": "ExpenseStatus", "write_owner": "Reconciliations.CONE"}
        ]
        expense_ent["fields"] = [
            {
                "name": "CompanyId",
                "logical_type": "int",
                "nullable": False,
                "constraints": ["gt_zero"],
                "cross_aggregate_strategy": "None",
            },
            {
                "name": "ExpenseStatus",
                "logical_type": "enum",
                "nullable": False,
                "constraints": ["valid_enum"],
                "cross_aggregate_strategy": "None",
            },
        ]
        expense_ent["invariants"] = []
        pkg["domain_data_model"]["entities"].append(expense_ent)
        pkg["domain_data_model"]["context_map"] = [
            {
                "context": "Banking",
                "relationship": "CustomerSupplier",
                "ownership": "local",
                "composition_strategy": "D_LocalJoin_And_Events",
            },
            {
                "context": "Invoices",
                "relationship": "CustomerSupplier",
                "ownership": "local",
                "composition_strategy": "D_LocalJoin_And_Events",
            },
            {
                "context": "Expenses",
                "relationship": "CustomerSupplier",
                "ownership": "local",
                "composition_strategy": "D_LocalJoin_And_Events",
            },
            {
                "context": "Disbursements",
                "target_entity": "ExpenseReconciliation",
                "relationship": "CustomerSupplier",
                "ownership": "local",
                "composition_strategy": "D_LocalJoin_And_Events",
            },
            {
                "context": "TreasuryCore",
                "target_entity": "ENT-CONE-ROOT",
                "relationship": "Conformist",
                "ownership": "local",
                "composition_strategy": "D_LocalJoin_And_Events",
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            pkg_path = os.path.join(tmpdir, "multi-root.json")
            out_dir = os.path.join(tmpdir, "compiled")
            with open(pkg_path, "w", encoding="utf-8", newline="\n") as handle:
                json.dump(pkg, handle, indent=2)

            proc = _run_compiler([
                pkg_path,
                "--out",
                out_dir,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--json",
            ])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            tech = _file_text(os.path.join(out_dir, "technical-review.md"))
            self.assertIn("Banking ||--o{ IncomeReconciliation", tech)
            self.assertIn("Invoices ||--o{ IncomeReconciliation", tech)
            self.assertNotIn("Invoices ||--o{ ExpenseReconciliation", tech)
            self.assertIn("Expenses ||--o{ ExpenseReconciliation", tech)
            self.assertIn("Disbursements ||--o{ ExpenseReconciliation", tech)
            self.assertIn("TreasuryCore ||--o{ ExpenseReconciliation", tech)

            chk = _run_compiler([
                pkg_path,
                "--out",
                out_dir,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--check",
                "--json",
            ])
            self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)
            self.assertTrue(json.loads(chk.stdout)["passed"])

    def test_generic_multi_root_er_mermaid_and_unresolved_target_fallback(self):
        base = _load_json(VALID_FIXTURE)
        pkg = copy.deepcopy(base)
        order_ent = copy.deepcopy(pkg["domain_data_model"]["entities"][0])
        order_ent["id"] = "ENT-ORDER"
        order_ent["name"] = "OrderFulfillment"
        order_ent["write_owner"] = "Fulfillment"
        order_ent["mutable_fields"] = [
            {"field": "OrderStatus", "write_owner": "Fulfillment"}
        ]
        order_ent["invariants"][0]["write_owner"] = "Fulfillment"

        ship_ent = copy.deepcopy(order_ent)
        ship_ent["id"] = "ENT-SHIP"
        ship_ent["name"] = "ShipmentTracking"
        ship_ent["write_owner"] = "Logistics"
        ship_ent["mutable_fields"] = [
            {"field": "TrackingState", "write_owner": "Logistics"}
        ]
        ship_ent["fields"] = [
            {
                "name": "TrackingState",
                "logical_type": "enum",
                "nullable": False,
                "constraints": ["valid_enum"],
                "cross_aggregate_strategy": "None",
            }
        ]
        ship_ent["invariants"] = []

        pkg["domain_data_model"]["entities"] = [order_ent, ship_ent]
        pkg["state_machines"][0]["entity_id"] = "ENT-ORDER"
        for evt in pkg["contracts_and_ui"]["event_contracts"]:
            evt["producer_entity_id"] = "ENT-ORDER"
        pkg["slices"][0]["entity_ids"] = ["ENT-ORDER"]
        pkg["domain_data_model"]["context_map"] = [
            {
                "context": "Billing",
                "relationship": "CustomerSupplier",
                "ownership": "local",
                "composition_strategy": "D_LocalJoin_And_Events",
            },
            {
                "context": "Shipments",
                "relationship": "CustomerSupplier",
                "ownership": "local",
                "composition_strategy": "D_LocalJoin_And_Events",
            },
            {
                "context": "Logistics",
                "relationship": "Conformist",
                "ownership": "remote",
                "composition_strategy": "E_Event_Driven",
            },
            {
                "context": "CarrierHub",
                "target_entity": "ENT-SHIP",
                "relationship": "AntiCorruptionLayer",
                "ownership": "remote",
                "composition_strategy": "E_Event_Driven",
            },
            {
                "context": "DispatchPortal",
                "target_entity": "ShipmentTracking",
                "relationship": "CustomerSupplier",
                "ownership": "local",
                "composition_strategy": "D_LocalJoin_And_Events",
            },
            {
                "context": "OrderTracking",
                "relationship": "CustomerSupplier",
                "ownership": "local",
                "composition_strategy": "D_LocalJoin_And_Events",
            },
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            pkg_path = os.path.join(tmpdir, "generic-multi-root.json")
            out_dir = os.path.join(tmpdir, "compiled")
            with open(pkg_path, "w", encoding="utf-8", newline="\n") as handle:
                json.dump(pkg, handle, indent=2)

            proc = _run_compiler([
                pkg_path,
                "--out",
                out_dir,
                "--adapter",
                "generic",
                "--json",
            ])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            tech = _file_text(os.path.join(out_dir, "technical-review.md"))
            self.assertIn("Billing ||--o{ OrderFulfillment", tech)
            self.assertIn("Shipments ||--o{ ShipmentTracking", tech)
            self.assertNotIn("Shipments ||--o{ OrderFulfillment", tech)
            self.assertIn("Logistics ||--o{ ShipmentTracking", tech)
            self.assertIn("CarrierHub ||--o{ ShipmentTracking", tech)
            self.assertIn("DispatchPortal ||--o{ ShipmentTracking", tech)
            # Tie (1 match on OrderFulfillment, 1 on ShipmentTracking) falls back to primary.
            self.assertIn("OrderTracking ||--o{ OrderFulfillment", tech)

        # Unresolved target_entity falls back to primary_entity_name with no phantom node.
        pkg_unresolved = copy.deepcopy(pkg)
        pkg_unresolved["domain_data_model"]["context_map"] = [
            {
                "context": "ExternalPartner",
                "target_entity": "PhantomAggregate",
                "relationship": "CustomerSupplier",
                "ownership": "remote",
                "composition_strategy": "E_Event_Driven",
            }
        ]
        byte_files, _ = design_package_compiler.build_compiled_outputs(
            pkg=pkg_unresolved,
            package_sha256="0" * 64,
            profile_name="none",
            profile_sha256=None,
            adapter="generic",
        )
        unresolved_tech = byte_files["technical-review.md"].decode("utf-8")
        self.assertIn("ExternalPartner ||--o{ OrderFulfillment", unresolved_tech)
        self.assertNotIn("PhantomAggregate", unresolved_tech)


class TestCompilerBoundaryHardening(unittest.TestCase):
    """Defense-in-depth containment checks for write_compiled_outputs and --out."""

    def test_write_compiled_outputs_rejects_traversal_and_unsafe_paths(self):
        bad_paths = (
            "../escape.md",
            "ado-briefs/../../escape.md",
            "ado-briefs\\PBI-1.md",
            "/abs/escape.md",
            "foo..bar.md",
            "agentic/specs/HUB-1.md",
            "agentic/other.md",
            "",
            ".",
        )
        for bad_rel in bad_paths:
            with self.subTest(rel_path=bad_rel):
                with tempfile.TemporaryDirectory() as tmpdir:
                    out_dir = os.path.join(tmpdir, "compiled")
                    with self.assertRaises(ValueError):
                        design_package_compiler.write_compiled_outputs(
                            out_dir, {"safe.md": b"ok\n", bad_rel: b"bad\n"}
                        )
                    self.assertFalse(os.path.exists(os.path.join(out_dir, "safe.md")))
                    self.assertFalse(os.path.exists(os.path.join(tmpdir, "escape.md")))

    def test_cli_rejects_out_targeting_agentic_specs(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_outs = (
                os.path.join(tmpdir, "agentic", "specs"),
                os.path.join(tmpdir, "ecosystems", "consede-erp", "agentic", "specs", "HUB-1"),
                os.path.join(tmpdir, "agentic", "specs") + "/",
            )
            for out_dir in bad_outs:
                for extra in (["--json"], [], ["--check", "--json"]):
                    with self.subTest(out_dir=out_dir, extra=extra):
                        proc = _run_compiler([
                            VALID_FIXTURE,
                            "--out",
                            out_dir,
                            "--adapter",
                            "consede-erp",
                            "--profile",
                            PROFILE_PATH,
                        ] + extra)
                        self.assertNotEqual(proc.returncode, 0)
                        self.assertTrue(all(ord(ch) < 128 for ch in proc.stdout + proc.stderr))
                        if "--json" in extra:
                            payload = json.loads(proc.stdout)
                            self.assertFalse(payload["passed"])
                            self.assertTrue(
                                any(err.get("code") == "AGENT-SPEC-BOUNDARY" for err in payload["errors"])
                            )
                        self.assertFalse(os.path.exists(out_dir))

            safe_out = os.path.join(tmpdir, "agentic", "design-packages", "DP-CONI-001")
            proc_ok = _run_compiler([
                VALID_FIXTURE,
                "--out",
                safe_out,
                "--adapter",
                "consede-erp",
                "--profile",
                PROFILE_PATH,
                "--json",
            ])
            self.assertEqual(proc_ok.returncode, 0, proc_ok.stdout + proc_ok.stderr)

    def test_cli_rejects_out_targeting_planning_specs_with_exit_2(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            bad_outs = (
                os.path.join(tmpdir, "planning", "foo", "specs"),
                os.path.join(tmpdir, "planning", "upstream-ai-standard", "specs", "HUB-931"),
                "planning/foo/specs",
            )
            for out_dir in bad_outs:
                for extra in (["--json"], [], ["--check", "--json"]):
                    with self.subTest(out_dir=out_dir, extra=extra):
                        proc = _run_compiler([
                            VALID_FIXTURE,
                            "--out",
                            out_dir,
                            "--adapter",
                            "generic",
                        ] + extra)
                        self.assertEqual(proc.returncode, 2, proc.stdout + proc.stderr)
                        self.assertTrue(all(ord(ch) < 128 for ch in proc.stdout + proc.stderr))
                        if "--json" in extra:
                            payload = json.loads(proc.stdout)
                            self.assertFalse(payload["passed"])
                            self.assertTrue(
                                any(err.get("code") == "AGENT-SPEC-BOUNDARY" for err in payload["errors"])
                            )
                        self.assertFalse(os.path.exists(out_dir))

            safe_planning = os.path.join(tmpdir, "planning", "foo", "design-packages", "DP-1")
            proc_ok = _run_compiler([
                VALID_FIXTURE,
                "--out",
                safe_planning,
                "--adapter",
                "generic",
                "--json",
            ])
            self.assertEqual(proc_ok.returncode, 0, proc_ok.stdout + proc_ok.stderr)

    def _create_dir_link(self, link_path, target_path):
        if os.name == "nt":
            proc = subprocess.run(
                ["cmd", "/c", "mklink", "/J", link_path, target_path],
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        else:
            os.symlink(target_path, link_path)

    def test_rejects_symlink_or_junction_inside_out_dir_without_writing(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            outside_dir = os.path.join(tmpdir, "outside")
            out_dir = os.path.join(tmpdir, "compiled")
            os.makedirs(outside_dir)
            os.makedirs(out_dir)
            sentinel = os.path.join(outside_dir, "keep.txt")
            with open(sentinel, "wb") as handle:
                handle.write(b"untouched\n")

            link_dir = os.path.join(out_dir, "ado-briefs")
            self._create_dir_link(link_dir, outside_dir)

            with self.assertRaises(ValueError):
                design_package_compiler.write_compiled_outputs(
                    out_dir,
                    {"safe.md": b"ok\n", "ado-briefs/PBI-CONI-01.md": b"escape\n"},
                )
            self.assertFalse(os.path.exists(os.path.join(out_dir, "safe.md")))
            self.assertFalse(os.path.exists(os.path.join(outside_dir, "PBI-CONI-01.md")))

            proc_compile = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "generic",
                "--json",
            ])
            self.assertEqual(proc_compile.returncode, 2, proc_compile.stdout + proc_compile.stderr)
            self.assertTrue(all(ord(ch) < 128 for ch in proc_compile.stdout + proc_compile.stderr))
            payload = json.loads(proc_compile.stdout)
            self.assertFalse(payload["passed"])
            self.assertTrue(any(err.get("code") == "E-OUTPUT-UNSAFE" for err in payload["errors"]))
            self.assertFalse(os.path.exists(os.path.join(out_dir, "business-review.md")))
            self.assertFalse(os.path.exists(os.path.join(outside_dir, "INDEX.md")))

            with self.assertRaises(ValueError):
                design_package_compiler.check_compiled_outputs(
                    out_dir, {"ado-briefs/INDEX.md": b"expected\n"}
                )

            proc_check = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "generic",
                "--check",
                "--json",
            ])
            self.assertEqual(proc_check.returncode, 2, proc_check.stdout + proc_check.stderr)
            check_payload = json.loads(proc_check.stdout)
            self.assertFalse(check_payload["passed"])
            self.assertTrue(any(err.get("code") == "E-OUTPUT-UNSAFE" for err in check_payload["errors"]))

            # Internal link inside out_dir pointing to sibling subdir is also rejected.
            internal_out = os.path.join(tmpdir, "internal-compiled")
            internal_target = os.path.join(internal_out, "real-sub")
            os.makedirs(internal_target)
            self._create_dir_link(os.path.join(internal_out, "adr-drafts"), internal_target)
            with self.assertRaises(ValueError):
                design_package_compiler.write_compiled_outputs(
                    internal_out, {"adr-drafts/INDEX.md": b"bad\n"}
                )
            self.assertFalse(os.path.exists(os.path.join(internal_target, "INDEX.md")))

    def test_symlink_or_junction_above_out_dir_allows_compile_and_check(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            real_root = os.path.join(tmpdir, "real-temp-root")
            link_root = os.path.join(tmpdir, "linked-temp-root")
            os.makedirs(real_root)
            self._create_dir_link(link_root, real_root)

            out_dir = os.path.join(link_root, "compiled")
            proc_compile = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "generic",
                "--json",
            ])
            self.assertEqual(proc_compile.returncode, 0, proc_compile.stdout + proc_compile.stderr)
            self.assertTrue(json.loads(proc_compile.stdout)["passed"])

            proc_check = _run_compiler([
                VALID_FIXTURE,
                "--out",
                out_dir,
                "--adapter",
                "generic",
                "--check",
                "--json",
            ])
            self.assertEqual(proc_check.returncode, 0, proc_check.stdout + proc_check.stderr)
            self.assertTrue(json.loads(proc_check.stdout)["passed"])


if __name__ == "__main__":
    unittest.main()
