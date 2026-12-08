#!/usr/bin/env python3
"""Unit tests for scripts/design_package_validator.py."""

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

import design_package_validator  # noqa: E402

VALIDATOR_PATH = os.path.join(SCRIPTS_DIR, "design_package_validator.py")
CONF_ROOT = os.path.join(
    REPO_ROOT, "standards", "upstream-agentic-standard", "conformance"
)
PROFILE_PATH = os.path.join(CONF_ROOT, "profiles", "enterprise-erp.json")
VALID_FIXTURE = os.path.join(
    CONF_ROOT, "tests", "valid", "coni-minimal-design-package.json"
)
INVALID_DIR = os.path.join(CONF_ROOT, "tests", "invalid")

NORMATIVE_ERROR_CODES = frozenset([
    "SCHEMA_INVALID",
    "INTENT_CHAIN_BROKEN",
    "BLOCKING_OPEN_QUESTION",
    "UNCONFIRMED_BUSINESS_FLOW",
    "PBI_TECH_LEAK",
    "DOMAIN_WRITE_OWNER_COLLISION",
    "FSM_UNREACHABLE_STATE",
    "FSM_DEAD_END",
    "FSM_TRANSITION_INCOMPLETE",
    "FSM_CASCADE_INVALID",
    "FSM_PROHIBITED_UNTESTED",
    "UX_AGGREGATED_MUTATION_FORBIDDEN",
    "UX_DESIGN_SYSTEM_GAP_UNGATED",
    "ORPHAN_REFERENCE",
    "CROSS_REF_CONTRADICTION",
    "TRACEABILITY_GAP",
    "SLICE_CYCLE",
    "SPIKE_NOT_DISCARDED",
    "PROFILE_VIOLATION",
])

SHA256_HEX_RE = re.compile(r"^[0-9a-f]{64}$")


def _file_sha256(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def _load_json(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def _run_validator(args):
    cmd = [sys.executable, VALIDATOR_PATH] + list(args)
    return subprocess.run(
        cmd,
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class TestDesignPackageValidatorCLI(unittest.TestCase):
    """CLI, SHA-256 reporting, and shipped conformance fixtures."""

    def test_help_flag_ascii(self):
        proc = _run_validator(["--help"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("--profile", proc.stdout)
        self.assertIn("--strict", proc.stdout)
        self.assertIn("--json", proc.stdout)
        self.assertTrue(all(ord(ch) < 128 for ch in proc.stdout))

    def test_missing_package_file_exits_two(self):
        missing = os.path.join(REPO_ROOT, "does-not-exist-design-package.json")
        proc = _run_validator([missing, "--json"])
        self.assertEqual(proc.returncode, 2)

    def test_valid_fixture_strict_with_profile(self):
        proc = _run_validator([
            VALID_FIXTURE,
            "--profile",
            PROFILE_PATH,
            "--strict",
            "--json",
        ])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        report = json.loads(proc.stdout)
        required_keys = {
            "passed",
            "package_id",
            "package_sha256",
            "work_class",
            "profile",
            "profile_sha256",
            "checks_run",
            "errors",
            "warnings",
        }
        self.assertEqual(set(report.keys()), required_keys)
        self.assertTrue(report["passed"])
        self.assertEqual(report["package_id"], "DP-CONI-001")
        self.assertEqual(report["work_class"], "L")
        self.assertEqual(report["profile"], "enterprise-erp")
        self.assertRegex(report["package_sha256"], SHA256_HEX_RE)
        self.assertEqual(report["package_sha256"], _file_sha256(VALID_FIXTURE))
        self.assertRegex(report["profile_sha256"], SHA256_HEX_RE)
        self.assertEqual(report["profile_sha256"], _file_sha256(PROFILE_PATH))
        self.assertIsInstance(report["checks_run"], list)
        self.assertGreater(len(report["checks_run"]), 0)
        self.assertEqual(report["errors"], [])

    def test_valid_fixture_without_profile_has_null_profile_sha256(self):
        proc = _run_validator([VALID_FIXTURE, "--strict", "--json"])
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        report = json.loads(proc.stdout)
        self.assertTrue(report["passed"])
        self.assertIsNone(report["profile_sha256"])

    def test_text_mode_output_is_ascii(self):
        proc = _run_validator([VALID_FIXTURE, "--profile", PROFILE_PATH, "--strict"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(all(ord(ch) < 128 for ch in proc.stdout))
        self.assertIn("PASS", proc.stdout)

    def test_all_shipped_invalid_fixtures_exact_error_sets(self):
        fixtures = sorted(
            name for name in os.listdir(INVALID_DIR) if name.endswith(".json")
        )
        self.assertEqual(len(fixtures), 5)
        for name in fixtures:
            fixture_path = os.path.join(INVALID_DIR, name)
            payload = _load_json(fixture_path)
            expected = set(payload["expected_errors"])
            with self.subTest(fixture=name):
                proc = _run_validator([
                    fixture_path,
                    "--profile",
                    PROFILE_PATH,
                    "--strict",
                    "--json",
                ])
                self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                report = json.loads(proc.stdout)
                self.assertFalse(report["passed"])
                actual = {item["code"] for item in report["errors"]}
                self.assertEqual(actual, expected)
                for item in report["errors"]:
                    self.assertEqual(
                        set(item.keys()), {"code", "location", "message"}
                    )
                    self.assertIn(item["code"], NORMATIVE_ERROR_CODES)


class TestAllNormativeErrorCodes(unittest.TestCase):
    """Synthetic coverage for every normative error code and conditional rule."""

    def setUp(self):
        self.base = _load_json(VALID_FIXTURE)
        self.profile = _load_json(PROFILE_PATH)

    def _validate(self, pkg, use_profile=True, strict=True):
        with tempfile.TemporaryDirectory() as tmpdir:
            pkg_path = os.path.join(tmpdir, "package.json")
            with open(pkg_path, "w", encoding="utf-8") as handle:
                json.dump(pkg, handle, indent=2)
            args = [pkg_path, "--json"]
            if use_profile:
                args.extend(["--profile", PROFILE_PATH])
            if strict:
                args.append("--strict")
            proc = _run_validator(args)
            return proc.returncode, json.loads(proc.stdout)

    def _error_codes(self, report):
        return {item["code"] for item in report["errors"]}

    def test_schema_invalid_missing_required_and_malformed_json(self):
        pkg = copy.deepcopy(self.base)
        del pkg["package_id"]
        rc, report = self._validate(pkg)
        self.assertEqual(rc, 1)
        self.assertIn("SCHEMA_INVALID", self._error_codes(report))

        with tempfile.TemporaryDirectory() as tmpdir:
            bad_path = os.path.join(tmpdir, "bad.json")
            with open(bad_path, "w", encoding="utf-8") as handle:
                handle.write("{not valid json")
            proc = _run_validator([bad_path, "--json"])
            self.assertEqual(proc.returncode, 1)
            bad_report = json.loads(proc.stdout)
            self.assertIn("SCHEMA_INVALID", self._error_codes(bad_report))

    def test_schema_invalid_class_s_gate_d_up_04(self):
        pkg = copy.deepcopy(self.base)
        pkg["work_class"] = "S"
        pkg["resume_test"]["resumable_from_request_and_diff"] = False
        rc, report = self._validate(pkg)
        self.assertEqual(rc, 1)
        self.assertIn("SCHEMA_INVALID", self._error_codes(report))

        pkg_ok = copy.deepcopy(self.base)
        pkg_ok["work_class"] = "S"
        pkg_ok["resume_test"] = {
            "resumable_from_request_and_diff": True,
            "high_risk_items": [],
            "rationale": "Fits inside existing Module Domain Anchor.",
        }
        rc_ok, report_ok = self._validate(pkg_ok)
        self.assertEqual(rc_ok, 0, report_ok)

    def test_schema_invalid_destructive_backfill_rules(self):
        pkg_no_adr = copy.deepcopy(self.base)
        pkg_no_adr["domain_data_model"]["entities"][0]["migration_class"] = (
            "destructive_backfill_required"
        )
        pkg_no_adr["adrs"] = []
        pkg_no_adr["slices"][0]["adr_ids"] = []
        rc, report = self._validate(pkg_no_adr)
        self.assertEqual(rc, 1)
        self.assertIn("SCHEMA_INVALID", self._error_codes(report))

        pkg_class_m = copy.deepcopy(self.base)
        pkg_class_m["work_class"] = "M"
        pkg_class_m["domain_data_model"]["entities"][0]["migration_class"] = (
            "destructive_backfill_required"
        )
        rc_m, report_m = self._validate(pkg_class_m)
        self.assertEqual(rc_m, 1)
        self.assertIn("SCHEMA_INVALID", self._error_codes(report_m))

        pkg_ok = copy.deepcopy(self.base)
        pkg_ok["work_class"] = "IRREVERSIBLE"
        pkg_ok["domain_data_model"]["entities"][0]["migration_class"] = (
            "destructive_backfill_required"
        )
        rc_ok, report_ok = self._validate(pkg_ok)
        self.assertEqual(rc_ok, 0, report_ok)

    def test_schema_invalid_closure_targets_missing_and_none_guard(self):
        pkg_missing = copy.deepcopy(self.base)
        pkg_missing["closure_targets"] = [
            item
            for item in pkg_missing["closure_targets"]
            if item["source_id"] != "INV-001"
        ]
        rc, report = self._validate(pkg_missing)
        self.assertEqual(rc, 1)
        self.assertEqual(self._error_codes(report), {"SCHEMA_INVALID"})

        for bad_pointer in ("none", "n/a", "see notes", "too short"):
            pkg_bad_ptr = copy.deepcopy(self.base)
            pkg_bad_ptr["closure_targets"][0] = {
                "source_id": "REQ-001",
                "home_type": "none",
                "pointer": bad_pointer,
            }
            rc_p, report_p = self._validate(pkg_bad_ptr)
            self.assertEqual(rc_p, 1)
            self.assertEqual(self._error_codes(report_p), {"SCHEMA_INVALID"})

        pkg_good_none = copy.deepcopy(self.base)
        pkg_good_none["closure_targets"][0] = {
            "source_id": "REQ-001",
            "home_type": "none",
            "pointer": "Temporary UI copy only; covered by parent acceptance test AC-001.",
        }
        rc_g, report_g = self._validate(pkg_good_none)
        self.assertEqual(rc_g, 0, report_g)

    def test_intent_chain_broken_and_amendment_link(self):
        pkg = copy.deepcopy(self.base)
        pkg["requirements"][0]["source_quote_id"] = "L99"
        rc, report = self._validate(pkg)
        self.assertEqual(rc, 1)
        self.assertEqual(self._error_codes(report), {"INTENT_CHAIN_BROKEN"})

        pkg_amended = copy.deepcopy(self.base)
        pkg_amended["original_request"]["amendments"].append({
            "id": "L2",
            "date": "2026-12-07",
            "channel": "chat",
            "verbatim": "Add audit reason requirement on reversal.",
        })
        pkg_amended["requirements"][1]["source_quote_id"] = "L2"
        rc_ok, report_ok = self._validate(pkg_amended)
        self.assertEqual(rc_ok, 0, report_ok)

    def test_blocking_open_question_and_unconfirmed_flow(self):
        pkg_deferred = copy.deepcopy(self.base)
        pkg_deferred["hot_spots"].append({
            "id": "HS-002",
            "question": "Which tax regime applies?",
            "owner": "Tax Lead",
            "severity": "BLOCKING",
            "status": "DEFERRED",
        })
        rc, report = self._validate(pkg_deferred)
        self.assertEqual(rc, 1)
        self.assertIn("BLOCKING_OPEN_QUESTION", self._error_codes(report))

        pkg_flow = copy.deepcopy(self.base)
        pkg_flow["business_flows"][0]["origen"] = "POR_DEFINIR"
        rc_f, report_f = self._validate(pkg_flow)
        self.assertEqual(rc_f, 1)
        self.assertEqual(self._error_codes(report_f), {"UNCONFIRMED_BUSINESS_FLOW"})

    def test_pbi_tech_leak_and_domain_ownership_collision(self):
        pkg_leak = copy.deepcopy(self.base)
        pkg_leak["business_rules"][0]["description"] = (
            "Validate via DbContext and SaveChangesAsync."
        )
        rc, report = self._validate(pkg_leak)
        self.assertEqual(rc, 1)
        self.assertEqual(self._error_codes(report), {"PBI_TECH_LEAK"})

        pkg_owner = copy.deepcopy(self.base)
        pkg_owner["domain_data_model"]["entities"][0]["mutable_fields"][0][
            "write_owner"
        ] = "ForeignModule"
        rc_o, report_o = self._validate(pkg_owner)
        self.assertEqual(rc_o, 1)
        self.assertEqual(self._error_codes(report_o), {"DOMAIN_WRITE_OWNER_COLLISION"})

    def test_fsm_unreachable_dead_end_incomplete_and_prohibited_untested(self):
        pkg_unreach = copy.deepcopy(self.base)
        pkg_unreach["state_machines"][0]["states"].append({
            "name": "GhostState",
            "terminal": True,
        })
        rc, report = self._validate(pkg_unreach)
        self.assertEqual(rc, 1)
        self.assertEqual(self._error_codes(report), {"FSM_UNREACHABLE_STATE"})

        pkg_dead = copy.deepcopy(self.base)
        pkg_dead["state_machines"][0]["states"][2]["terminal"] = False
        rc_d, report_d = self._validate(pkg_dead)
        self.assertEqual(rc_d, 1)
        self.assertEqual(self._error_codes(report_d), {"FSM_DEAD_END"})

        pkg_incomp = copy.deepcopy(self.base)
        pkg_incomp["state_machines"][0]["transitions"][0]["guard"] = ""
        rc_i, report_i = self._validate(pkg_incomp)
        self.assertEqual(rc_i, 1)
        self.assertEqual(self._error_codes(report_i), {"FSM_TRANSITION_INCOMPLETE"})

        pkg_prohib = copy.deepcopy(self.base)
        pkg_prohib["state_machines"][0]["prohibited_transitions"][0][
            "negative_ac_id"
        ] = "AC-001"
        rc_p, report_p = self._validate(pkg_prohib)
        self.assertEqual(rc_p, 1)
        self.assertEqual(self._error_codes(report_p), {"FSM_PROHIBITED_UNTESTED"})

    def test_fsm_cascade_invalid_and_valid_internal_external(self):
        pkg_bad = copy.deepcopy(self.base)
        pkg_bad["state_machines"][0]["transitions"][0]["cascade_target"] = {
            "fsm_id": "FSM-MISSING",
            "event": "NonExistentEvent",
        }
        rc, report = self._validate(pkg_bad)
        self.assertEqual(rc, 1)
        self.assertEqual(self._error_codes(report), {"FSM_CASCADE_INVALID"})

        pkg_ext = copy.deepcopy(self.base)
        pkg_ext["state_machines"][0]["transitions"][0]["cascade_target"] = {
            "fsm_id": "FSM-INVOICES",
            "event": "IncomeReconciliationConfirmed",
        }
        rc_ext, report_ext = self._validate(pkg_ext)
        self.assertEqual(rc_ext, 0, report_ext)

        pkg_int = copy.deepcopy(self.base)
        pkg_int["state_machines"].append({
            "id": "FSM-AUDIT-01",
            "entity_id": "ENT-RECON",
            "initial_state": "Open",
            "states": [
                {"name": "Open", "terminal": False},
                {"name": "Closed", "terminal": True},
            ],
            "transitions": [
                {
                    "id": "TR-003",
                    "from": "Open",
                    "to": "Closed",
                    "event": "RecordAudit",
                    "guard": "confirmed",
                    "actor": "System",
                    "permission": "Audit-Write",
                    "effects": ["Write audit log"],
                    "rule_ids": ["BR-001"],
                    "cascade_target": None,
                }
            ],
            "prohibited_transitions": [],
        })
        pkg_int["state_machines"][0]["transitions"][0]["cascade_target"] = {
            "fsm_id": "FSM-AUDIT-01",
            "event": "RecordAudit",
        }
        rc_int, report_int = self._validate(pkg_int)
        self.assertEqual(rc_int, 0, report_int)

    def test_ux_aggregated_mutation_forbidden_and_design_system_gap_ungated(self):
        pkg_agg = copy.deepcopy(self.base)
        pkg_agg["contracts_and_ui"]["ux_screens"][0]["actions"][0][
            "allowed_in_aggregated_view"
        ] = True
        rc, report = self._validate(pkg_agg)
        self.assertEqual(rc, 1)
        self.assertEqual(self._error_codes(report), {"UX_AGGREGATED_MUTATION_FORBIDDEN"})

        pkg_no_ro = copy.deepcopy(self.base)
        pkg_no_ro["contracts_and_ui"]["ux_screens"][0]["mandatory_states"] = [
            "loading",
            "empty",
            "error",
            "read_only",
            "destructive_confirm",
        ]
        rc_ro, report_ro = self._validate(pkg_no_ro)
        self.assertEqual(rc_ro, 1)
        self.assertEqual(
            self._error_codes(report_ro), {"UX_AGGREGATED_MUTATION_FORBIDDEN"}
        )

        pkg_gap = copy.deepcopy(self.base)
        pkg_gap["contracts_and_ui"]["ux_screens"][0]["design_system_gap"] = {
            "has_gap": True,
            "proposal_required": False,
            "notes": "Need custom split-pane grid.",
        }
        rc_g, report_g = self._validate(pkg_gap)
        self.assertEqual(rc_g, 1)
        self.assertEqual(self._error_codes(report_g), {"UX_DESIGN_SYSTEM_GAP_UNGATED"})

    def test_orphan_reference_cross_ref_contradiction_and_traceability_gap(self):
        pkg_orphan = copy.deepcopy(self.base)
        pkg_orphan["slices"][0]["adr_ids"] = ["ADR-DOES-NOT-EXIST"]
        rc, report = self._validate(pkg_orphan)
        self.assertEqual(rc, 1)
        self.assertEqual(self._error_codes(report), {"ORPHAN_REFERENCE"})

        pkg_contra = copy.deepcopy(self.base)
        pkg_contra["contracts_and_ui"]["api_operations"][0]["rule_ids"] = ["BR-002"]
        rc_c, report_c = self._validate(pkg_contra)
        self.assertEqual(rc_c, 1)
        self.assertEqual(self._error_codes(report_c), {"CROSS_REF_CONTRADICTION"})

        pkg_gap = copy.deepcopy(self.base)
        pkg_gap["requirements"].append({
            "id": "REQ-003",
            "source_quote_id": "L1",
            "ears_text": "WHEN user exports log THE SYSTEM SHALL emit CSV.",
            "priority": "SHOULD",
        })
        pkg_gap["closure_targets"].append({
            "source_id": "REQ-003",
            "home_type": "automated_test",
            "pointer": "tests/ExportTests.cs",
        })
        rc_t, report_t = self._validate(pkg_gap)
        self.assertEqual(rc_t, 1)
        self.assertEqual(self._error_codes(report_t), {"TRACEABILITY_GAP"})

    def test_slice_cycle(self):
        pkg = copy.deepcopy(self.base)
        slice_two = copy.deepcopy(pkg["slices"][0])
        slice_two["id"] = "SL-002"
        slice_two["depends_on"] = ["SL-001"]
        pkg["slices"][0]["depends_on"] = ["SL-002"]
        pkg["slices"].append(slice_two)
        rc, report = self._validate(pkg)
        self.assertEqual(rc, 1)
        self.assertEqual(self._error_codes(report), {"SLICE_CYCLE"})

    def test_spike_not_discarded_unconditional_even_without_profile(self):
        pkg = copy.deepcopy(self.base)
        pkg["spikes"][0]["code_discarded"] = False
        rc, report = self._validate(pkg, use_profile=False)
        self.assertEqual(rc, 1)
        self.assertEqual(self._error_codes(report), {"SPIKE_NOT_DISCARDED"})

    def test_profile_violation_tenant_route_and_permission(self):
        pkg_tenant = copy.deepcopy(self.base)
        pkg_tenant["domain_data_model"]["entities"][0]["tenant_policy"] = (
            "GlobalCatalog"
        )
        rc_t, report_t = self._validate(pkg_tenant)
        self.assertEqual(rc_t, 1)
        self.assertEqual(self._error_codes(report_t), {"PROFILE_VIOLATION"})

        pkg_route = copy.deepcopy(self.base)
        pkg_route["contracts_and_ui"]["ux_screens"][0]["route"] = "/cnd/reconciliations"
        rc_r, report_r = self._validate(pkg_route)
        self.assertEqual(rc_r, 1)
        self.assertEqual(self._error_codes(report_r), {"PROFILE_VIOLATION"})

        pkg_perm = copy.deepcopy(self.base)
        pkg_perm["contracts_and_ui"]["api_operations"][0]["permission"] = ""
        rc_p, report_p = self._validate(pkg_perm)
        self.assertEqual(rc_p, 1)
        self.assertEqual(self._error_codes(report_p), {"PROFILE_VIOLATION"})

    def test_id_regexes_reject_trailing_newline(self):
        pkg_id_nl = copy.deepcopy(self.base)
        pkg_id_nl["package_id"] = "DP-CONI-001\n"
        rc, report = self._validate(pkg_id_nl)
        self.assertEqual(rc, 1)
        self.assertEqual(self._error_codes(report), {"SCHEMA_INVALID"})

        pkg_pbi_nl = copy.deepcopy(self.base)
        pkg_pbi_nl["pbi_drafts"][0]["id"] = "PBI-CONI-01\n"
        pkg_pbi_nl["slices"][0]["pbi_id"] = "PBI-CONI-01\n"
        rc_pbi, report_pbi = self._validate(pkg_pbi_nl)
        self.assertEqual(rc_pbi, 1)
        self.assertEqual(self._error_codes(report_pbi), {"SCHEMA_INVALID"})

        pkg_l1_nl = copy.deepcopy(self.base)
        pkg_l1_nl["original_request"]["l1_id"] = "L1\n"
        rc_l1, report_l1 = self._validate(pkg_l1_nl)
        self.assertEqual(rc_l1, 1)
        self.assertIn("SCHEMA_INVALID", self._error_codes(report_l1))

        pkg_req_nl = copy.deepcopy(self.base)
        pkg_req_nl["requirements"][0]["id"] = "REQ-001\n"
        rc_req, report_req = self._validate(pkg_req_nl)
        self.assertEqual(rc_req, 1)
        self.assertIn("SCHEMA_INVALID", self._error_codes(report_req))

    def test_profile_field_type_mismatch_raises_profile_violation(self):
        bad_cases = [
            ("profile_id", 123),
            ("version", ["1.0.0"]),
            ("description", ""),
            ("require_tenant_aware_aggregate_roots", "false"),
            ("forbid_mutating_in_aggregated_view", "true"),
            ("require_aggregated_view_readonly_state", 1),
            ("require_permission_on_mutations", "yes"),
            ("forbidden_local_route_prefixes", "/cnd/"),
            ("forbidden_local_route_prefixes", [123]),
            ("require_design_system_proposal_on_gap", []),
            ("pbi_forbidden_patterns", "DbContext"),
            ("pbi_forbidden_patterns", [42]),
        ]
        for field_name, bad_val in bad_cases:
            with self.subTest(field=field_name, value=bad_val):
                bad_profile = copy.deepcopy(self.profile)
                bad_profile[field_name] = bad_val
                with tempfile.TemporaryDirectory() as tmpdir:
                    pkg_path = os.path.join(tmpdir, "package.json")
                    prof_path = os.path.join(tmpdir, "profile.json")
                    with open(pkg_path, "w", encoding="utf-8") as handle:
                        json.dump(self.base, handle, indent=2)
                    with open(prof_path, "w", encoding="utf-8") as handle:
                        json.dump(bad_profile, handle, indent=2)
                    proc = _run_validator([
                        pkg_path, "--profile", prof_path, "--strict", "--json"
                    ])
                    self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                    report = json.loads(proc.stdout)
                    self.assertIn("PROFILE_VIOLATION", self._error_codes(report))

                direct_errors = []
                design_package_validator.validate_profile_rules(
                    self.base,
                    bad_profile,
                    lambda c, l, m: direct_errors.append((c, l, m)),
                )
                self.assertTrue(
                    any(code == "PROFILE_VIOLATION" for code, _, _ in direct_errors),
                    "Expected PROFILE_VIOLATION directly for %s=%r" % (field_name, bad_val),
                )

    def test_global_catalog_adr_exemption_word_boundary_and_non_superseded(self):
        def _pkg_with_adr(status, decision):
            pkg = copy.deepcopy(self.base)
            pkg["domain_data_model"]["entities"][0]["id"] = "ENT-TAX"
            pkg["domain_data_model"]["entities"][0]["name"] = "TaxCatalog"
            pkg["domain_data_model"]["entities"][0]["tenant_policy"] = "GlobalCatalog"
            pkg["state_machines"][0]["entity_id"] = "ENT-TAX"
            pkg["contracts_and_ui"]["event_contracts"][0]["producer_entity_id"] = "ENT-TAX"
            pkg["contracts_and_ui"]["event_contracts"][1]["producer_entity_id"] = "ENT-TAX"
            pkg["slices"][0]["entity_ids"] = ["ENT-TAX"]
            pkg["adrs"][0]["status"] = status
            pkg["adrs"][0]["title"] = "Catalog boundary"
            pkg["adrs"][0]["context"] = "Shared reference data."
            pkg["adrs"][0]["decision"] = decision
            return pkg

        rc_sup, rep_sup = self._validate(
            _pkg_with_adr("superseded", "Entity ENT-TAX (TaxCatalog) is GlobalCatalog.")
        )
        self.assertEqual(rc_sup, 1)
        self.assertEqual(self._error_codes(rep_sup), {"PROFILE_VIOLATION"})

        for bad_decision in (
            "Entity ENT-TAX uses NotGlobalCatalog policy.",
            "Entity ENT-TAX-EXEMPT uses GlobalCatalog policy.",
            "Entity TaxCatalogEntry uses GlobalCatalog policy.",
        ):
            with self.subTest(decision=bad_decision):
                rc_bad, rep_bad = self._validate(_pkg_with_adr("accepted", bad_decision))
                self.assertEqual(rc_bad, 1)
                self.assertEqual(self._error_codes(rep_bad), {"PROFILE_VIOLATION"})

        for good_status, good_decision in (
            ("accepted", "Entity `ENT-TAX` uses `GlobalCatalog` policy."),
            ("proposed", "Entity TaxCatalog uses GlobalCatalog policy."),
        ):
            with self.subTest(status=good_status, decision=good_decision):
                rc_ok, rep_ok = self._validate(_pkg_with_adr(good_status, good_decision))
                self.assertEqual(rc_ok, 0, rep_ok)

    def test_pbi_tech_leak_scans_linked_ac_and_flow_prose_while_allowing_commands(self):
        self.assertIn("pbi_prose_forbidden_patterns", self.profile)

        leak_cases = [
            (
                "acceptance_criteria.given",
                lambda p: p["acceptance_criteria"][0].__setitem__(
                    "given", "Active CompanyId > 0 in session"
                ),
            ),
            (
                "acceptance_criteria.when",
                lambda p: p["acceptance_criteria"][0].__setitem__(
                    "when", "RequireCompanyOrNotify validates request"
                ),
            ),
            (
                "acceptance_criteria.then",
                lambda p: p["acceptance_criteria"][0].__setitem__(
                    "then", "IncomeReconciliation transitions and returns JWT"
                ),
            ),
            (
                "business_flows.main_steps",
                lambda p: p["business_flows"][0]["main_steps"].append(
                    "Backend validates JWT and updates BankMovement."
                ),
            ),
            (
                "business_flows.alternate_flows",
                lambda p: p["business_flows"][0]["alternate_flows"].append(
                    "Fallback resolves InvoiceId from read table."
                ),
            ),
            (
                "pbi_drafts.why",
                lambda p: p["pbi_drafts"][0].__setitem__(
                    "why", "Avoids UserRef leakage in ReadModel."
                ),
            ),
        ]
        for label, mutator in leak_cases:
            with self.subTest(case=label):
                pkg = copy.deepcopy(self.base)
                mutator(pkg)
                rc, report = self._validate(pkg, use_profile=True, strict=True)
                self.assertEqual(rc, 1, "%s expected fail: %s" % (label, report))
                self.assertFalse(report["passed"])
                self.assertIn("PBI_TECH_LEAK", self._error_codes(report))

        # Commands/domain_events allow PascalCase domain IDs while staying checked by pbi_forbidden_patterns.
        clean_pkg = copy.deepcopy(self.base)
        clean_pkg["pbi_drafts"][0]["actor"] = "Treasury Analyst"
        clean_pkg["pbi_drafts"][0]["title"] = "Confirm bank credit and issued invoice match"
        clean_pkg["business_flows"][0]["commands"] = [
            "ConfirmIncomeReconciliation",
            "ReverseIncomeReconciliation",
        ]
        clean_pkg["business_flows"][0]["domain_events"] = [
            "IncomeReconciliationConfirmed",
            "IncomeReconciliationReversed",
        ]
        clean_pkg["business_flows"][0]["main_steps"] = [
            "Treasury selects unconfirmed bank credits and issued invoices within active company.",
            "Treasury confirms match within 0.50 MXN tolerance.",
        ]
        clean_pkg["acceptance_criteria"][0]["given"] = (
            "Unconfirmed bank credits and issued invoices within tolerance for active company"
        )
        clean_pkg["acceptance_criteria"][0]["when"] = "Treasury confirms reconciliation"
        clean_pkg["acceptance_criteria"][0]["then"] = "Confirmed reconciliation is recorded"
        rc_clean, rep_clean = self._validate(clean_pkg, use_profile=True, strict=True)
        self.assertEqual(rc_clean, 0, rep_clean)

        # Commands still fail PBI_TECH_LEAK if they match base pbi_forbidden_patterns.
        bad_cmd_pkg = copy.deepcopy(clean_pkg)
        bad_cmd_pkg["business_flows"][0]["commands"] = ["DbContextSaveCommand"]
        rc_cmd, rep_cmd = self._validate(bad_cmd_pkg, use_profile=True, strict=True)
        self.assertEqual(rc_cmd, 1, rep_cmd)
        self.assertIn("PBI_TECH_LEAK", self._error_codes(rep_cmd))

        # Backward compatibility: profile=None and profile omitting pbi_prose_forbidden_patterns pass.
        rc_noprof, rep_noprof = self._validate(self.base, use_profile=False, strict=True)
        self.assertEqual(rc_noprof, 0, rep_noprof)

        prof_without_prose = copy.deepcopy(self.profile)
        del prof_without_prose["pbi_prose_forbidden_patterns"]
        with tempfile.TemporaryDirectory() as tmpdir:
            pkg_path = os.path.join(tmpdir, "package.json")
            prof_path = os.path.join(tmpdir, "profile.json")
            with open(pkg_path, "w", encoding="utf-8") as handle:
                json.dump(clean_pkg, handle, indent=2)
            with open(prof_path, "w", encoding="utf-8") as handle:
                json.dump(prof_without_prose, handle, indent=2)
            proc = _run_validator([pkg_path, "--profile", prof_path, "--strict", "--json"])
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertTrue(json.loads(proc.stdout)["passed"])

    def test_pbi_prose_forbidden_patterns_invalid_raises_profile_violation(self):
        for bad_val in ("CompanyId", [42], ["[unclosed"], ["CompanyId", "[unclosed"]):
            with self.subTest(value=bad_val):
                bad_profile = copy.deepcopy(self.profile)
                bad_profile["pbi_prose_forbidden_patterns"] = bad_val
                pkg_with_leak = copy.deepcopy(self.base)
                pkg_with_leak["business_rules"][0]["description"] = (
                    "Validate via DbContext and SaveChangesAsync."
                )
                with tempfile.TemporaryDirectory() as tmpdir:
                    pkg_path = os.path.join(tmpdir, "package.json")
                    prof_path = os.path.join(tmpdir, "profile.json")
                    with open(pkg_path, "w", encoding="utf-8") as handle:
                        json.dump(pkg_with_leak, handle, indent=2)
                    with open(prof_path, "w", encoding="utf-8") as handle:
                        json.dump(bad_profile, handle, indent=2)
                    proc = _run_validator([
                        pkg_path, "--profile", prof_path, "--strict", "--json"
                    ])
                    self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
                    report = json.loads(proc.stdout)
                    codes = self._error_codes(report)
                    self.assertIn("PROFILE_VIOLATION", codes)
                    self.assertIn("PBI_TECH_LEAK", codes)
                    prose_profile_errs = [
                        err
                        for err in report["errors"]
                        if err["code"] == "PROFILE_VIOLATION"
                        and err["location"] == "profile.pbi_prose_forbidden_patterns"
                    ]
                    self.assertEqual(len(prose_profile_errs), 1)

                direct_profile_errors = []
                design_package_validator.validate_profile_rules(
                    self.base,
                    bad_profile,
                    lambda c, l, m: direct_profile_errors.append((c, l, m)),
                )
                self.assertTrue(
                    any(
                        c == "PROFILE_VIOLATION"
                        and loc == "profile.pbi_prose_forbidden_patterns"
                        for c, loc, _ in direct_profile_errors
                    ),
                    "Expected standalone PROFILE_VIOLATION for %r" % (bad_val,),
                )

                direct_leak_errors = []
                design_package_validator.validate_pbi_tech_leak(
                    pkg_with_leak,
                    bad_profile,
                    lambda c, l, m: direct_leak_errors.append((c, l, m)),
                )
                self.assertTrue(
                    any(c == "PROFILE_VIOLATION" for c, _, _ in direct_leak_errors)
                )
                self.assertTrue(
                    any(c == "PBI_TECH_LEAK" for c, _, _ in direct_leak_errors)
                )

    def test_invalid_pbi_prose_patterns_still_applies_valid_prose_patterns(self):
        bad_profile = copy.deepcopy(self.profile)
        bad_profile["pbi_prose_forbidden_patterns"] = ["CompanyId", "[unclosed"]
        pkg = copy.deepcopy(self.base)
        pkg["business_flows"][0]["origen_detail"] = "workshop with CompanyId filter"
        with tempfile.TemporaryDirectory() as tmpdir:
            pkg_path = os.path.join(tmpdir, "package.json")
            prof_path = os.path.join(tmpdir, "profile.json")
            with open(pkg_path, "w", encoding="utf-8") as handle:
                json.dump(pkg, handle, indent=2)
            with open(prof_path, "w", encoding="utf-8") as handle:
                json.dump(bad_profile, handle, indent=2)
            proc = _run_validator([
                pkg_path, "--profile", prof_path, "--strict", "--json"
            ])
            self.assertEqual(proc.returncode, 1, proc.stdout + proc.stderr)
            report = json.loads(proc.stdout)
            codes = self._error_codes(report)
            self.assertEqual(codes, {"PROFILE_VIOLATION", "PBI_TECH_LEAK"})

    def test_origen_detail_schema_and_pbi_tech_leak(self):
        pkg_ok = copy.deepcopy(self.base)
        pkg_ok["business_flows"][0]["origen_detail"] = "workshop Treasury 2026-12-07"
        rc_ok, rep_ok = self._validate(pkg_ok)
        self.assertEqual(rc_ok, 0, rep_ok)

        for bad_detail in ("", "   ", "line1\nline2", "line1\rline2", 123, None):
            with self.subTest(origen_detail=bad_detail):
                pkg_bad = copy.deepcopy(self.base)
                pkg_bad["business_flows"][0]["origen_detail"] = bad_detail
                rc_bad, rep_bad = self._validate(pkg_bad)
                self.assertEqual(rc_bad, 1)
                self.assertIn("SCHEMA_INVALID", self._error_codes(rep_bad))
                self.assertTrue(
                    any(
                        err["code"] == "SCHEMA_INVALID"
                        and err["location"] == "$.business_flows[0].origen_detail"
                        for err in rep_bad["errors"]
                    )
                )

        for leak_detail in (
            "confirmed via DbContext handler",
            "captured with CompanyId scope",
        ):
            with self.subTest(leak_detail=leak_detail):
                pkg_leak = copy.deepcopy(self.base)
                pkg_leak["business_flows"][0]["origen_detail"] = leak_detail
                rc_lk, rep_lk = self._validate(pkg_leak)
                self.assertEqual(rc_lk, 1)
                self.assertEqual(self._error_codes(rep_lk), {"PBI_TECH_LEAK"})
                self.assertEqual(
                    rep_lk["errors"][0]["location"],
                    "$.business_flows[0].origen_detail",
                )

    def test_context_map_target_entity_schema_and_orphan_reference(self):
        for good_target in ("ENT-RECON", "IncomeReconciliation"):
            with self.subTest(target_entity=good_target):
                pkg_ok = copy.deepcopy(self.base)
                pkg_ok["domain_data_model"]["context_map"][0]["target_entity"] = good_target
                rc_ok, rep_ok = self._validate(pkg_ok)
                self.assertEqual(rc_ok, 0, rep_ok)

        for bad_target in ("", "   ", 42, None):
            with self.subTest(bad_target=bad_target):
                pkg_bad = copy.deepcopy(self.base)
                pkg_bad["domain_data_model"]["context_map"][0]["target_entity"] = bad_target
                rc_bad, rep_bad = self._validate(pkg_bad)
                self.assertEqual(rc_bad, 1)
                self.assertEqual(self._error_codes(rep_bad), {"SCHEMA_INVALID"})
                self.assertEqual(
                    rep_bad["errors"][0]["location"],
                    "$.domain_data_model.context_map[0].target_entity",
                )

        for orphan_target in ("ENT-MISSING", "GhostEntity"):
            with self.subTest(orphan_target=orphan_target):
                pkg_orp = copy.deepcopy(self.base)
                pkg_orp["domain_data_model"]["context_map"][0]["target_entity"] = orphan_target
                rc_orp, rep_orp = self._validate(pkg_orp)
                self.assertEqual(rc_orp, 1)
                self.assertEqual(self._error_codes(rep_orp), {"ORPHAN_REFERENCE"})
                self.assertEqual(
                    rep_orp["errors"][0]["location"],
                    "$.domain_data_model.context_map[0].target_entity",
                )


if __name__ == "__main__":
    unittest.main()
