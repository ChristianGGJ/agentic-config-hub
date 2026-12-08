#!/usr/bin/env python3
"""Deterministic AI-DoR design package validator for upstream-agentic-standard.

Validates Design Package JSON documents offline using the Python standard
library only (script contract C1-C8). Emits reports conforming to
aidor-report.schema.json and enforces all 19 normative error codes in
standards/upstream-agentic-standard/conformance/README.md.

Usage:
    python scripts/design_package_validator.py <package.json>
    python scripts/design_package_validator.py <package.json> --profile <profile.json> --strict --json
"""

import argparse
import hashlib
import json
import os
import re
import sys
from typing import Any, Dict, List, Optional, Set, Tuple

# Regex anchors mirrored from conformance/schemas/*.json
RE_PACKAGE_ID = re.compile(r"^DP-[A-Z0-9-]+\Z")
RE_L1_ID = re.compile(r"^L1\Z")
RE_AMENDMENT_ID = re.compile(r"^L([2-9]|[1-9][0-9]+)\Z")
RE_HOT_SPOT_ID = re.compile(r"^HS-[0-9]+\Z")
RE_EXP_ID = re.compile(r"^EXP-[0-9]+\Z")
RE_OBS_ID = re.compile(r"^OBS-[0-9]+\Z")
RE_REQ_ID = re.compile(r"^REQ-[0-9]+\Z")
RE_SOURCE_QUOTE_ID = re.compile(r"^L[0-9]+\Z")
RE_OOS_ID = re.compile(r"^OOS-[0-9]+\Z")
RE_FLOW_ID = re.compile(r"^FL-[0-9]+\Z")
RE_RULE_ID = re.compile(r"^BR-[0-9]+\Z")
RE_PBI_ID = re.compile(r"^PBI-[A-Z0-9-]+\Z")
RE_ENTITY_ID = re.compile(r"^ENT-[A-Z0-9-]+\Z")
RE_INV_ID = re.compile(r"^INV-[0-9]+\Z")
RE_FSM_ID = re.compile(r"^FSM-[A-Z0-9-]+\Z")
RE_TR_ID = re.compile(r"^TR-[0-9]+\Z")
RE_DT_ID = re.compile(r"^DT-[0-9]+\Z")
RE_OP_ID = re.compile(r"^OP-[A-Z0-9-]+\Z")
RE_EVT_ID = re.compile(r"^EVT-[A-Z0-9-]+\Z")
RE_UI_ID = re.compile(r"^UI-[A-Z0-9-]+\Z")
RE_AC_ID = re.compile(r"^AC-[0-9]+\Z")
RE_ADR_ID = re.compile(r"^ADR-[A-Z0-9-]+\Z")
RE_SLICE_ID = re.compile(r"^SL-[0-9]+\Z")

SCALES = ("module_anchor", "pre_us_loop")
WORK_CLASSES = ("S", "M", "L", "IRREVERSIBLE")
HOT_SPOT_SEVERITIES = ("BLOCKING", "NON_BLOCKING")
HOT_SPOT_STATUSES = ("POR_DEFINIR", "RESOLVED", "DEFERRED")
SPIKE_MODES = ("read_only_probe", "throwaway_code_spike")
PRIORITIES = ("MUST", "SHOULD", "MAY")
FLOW_ORIGENS = ("gathered", "proposed_validated", "POR_DEFINIR")
CONTEXT_OWNERSHIPS = ("local", "remote")
ENTITY_ROLES = ("AggregateRoot", "InternalEntity", "ValueObject", "Snapshot", "ReadModel")
TENANT_POLICIES = ("TenantAwareEntity", "InheritedFromRoot", "GlobalCatalog")
MIGRATION_CLASSES = ("none", "additive", "destructive_backfill_required")
CROSS_AGG_STRATEGIES = ("LocalFK", "TypedRef", "Snapshot", "None")
HTTP_METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE")
UX_ARCHETYPES = (
    "crud_list",
    "crud_admin",
    "reconciliation_workbench",
    "approval_inbox",
    "wizard",
    "master_detail",
    "audited_viewer",
    "dashboard",
)
AC_KINDS = (
    "happy_path",
    "business_rule_rejection",
    "illegal_transition",
    "tenant_isolation",
    "ui_state",
)
ADR_STATUSES = ("proposed", "accepted", "superseded")
CLOSURE_HOME_TYPES = ("automated_test", "context_pack", "adr", "validator_rule", "none")
BARE_CLOSURE_POINTERS = frozenset(["none", "n/a", "na", "see notes", "tbd", "por_definir"])

REQUIRED_TOP_LEVEL_KEYS = (
    "schema_version",
    "package_id",
    "title",
    "scale",
    "work_class",
    "profile",
    "target_ecosystem",
    "resume_test",
    "original_request",
    "as_is_inventory",
    "hot_spots",
    "spikes",
    "requirements",
    "out_of_scope",
    "business_flows",
    "business_rules",
    "pbi_drafts",
    "domain_data_model",
    "state_machines",
    "contracts_and_ui",
    "acceptance_criteria",
    "adrs",
    "slices",
    "closure_targets",
)

REQUIRED_PROFILE_KEYS = (
    "profile_id",
    "version",
    "description",
    "require_tenant_aware_aggregate_roots",
    "forbid_mutating_in_aggregated_view",
    "require_aggregated_view_readonly_state",
    "require_permission_on_mutations",
    "forbidden_local_route_prefixes",
    "require_design_system_proposal_on_gap",
    "pbi_forbidden_patterns",
)

DEFAULT_PBI_FORBIDDEN_PATTERNS = (
    r"DbContext",
    r"MediatR",
    r"Mapster",
    r"EntityTypeConfiguration",
    r"SaveChangesAsync",
    r"CommandHandler",
    r"QueryHandler",
    r"HTTP\s+[1-5][0-9]{2}",
)


def _ascii(value: Any) -> str:
    """Return an ASCII-safe string representation."""
    text = str(value)
    return text.encode("ascii", "replace").decode("ascii")


def _sha256_file(path: str) -> Tuple[Optional[bytes], str]:
    """Read raw bytes and return (bytes, 64-hex sha256) or (None, '')."""
    with open(path, "rb") as handle:
        raw = handle.read()
    return raw, hashlib.sha256(raw).hexdigest()


def _is_int(value: Any) -> bool:
    """True for integers, excluding booleans."""
    return isinstance(value, int) and not isinstance(value, bool)


def _is_nonempty_str(value: Any) -> bool:
    """True for strings with at least one character."""
    return isinstance(value, str) and len(value) >= 1


def _is_trimmed_nonempty_str(value: Any) -> bool:
    """True for strings with non-whitespace characters."""
    return isinstance(value, str) and value.strip() != ""


def _is_str_list(value: Any) -> bool:
    """True when value is a list containing only strings."""
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _finding(code: str, location: str, message: str) -> Dict[str, str]:
    """Build an aidor-report error or warning entry."""
    return {
        "code": _ascii(code),
        "location": _ascii(location),
        "message": _ascii(message),
    }


def _check_required_str(
    obj: Dict[str, Any],
    key: str,
    location: str,
    add_error: Any,
    pattern: Optional[Any] = None,
    enum_values: Optional[Tuple[str, ...]] = None,
    min_len: int = 1,
) -> Optional[str]:
    """Validate a required string field against length, regex, and enum."""
    if key not in obj:
        add_error("SCHEMA_INVALID", location, "Missing required field '%s'." % key)
        return None
    val = obj[key]
    if not isinstance(val, str):
        add_error("SCHEMA_INVALID", "%s.%s" % (location, key), "Expected string.")
        return None
    if len(val) < min_len:
        add_error(
            "SCHEMA_INVALID",
            "%s.%s" % (location, key),
            "String length must be at least %d." % min_len,
        )
        return val
    if pattern is not None and not pattern.match(val):
        add_error(
            "SCHEMA_INVALID",
            "%s.%s" % (location, key),
            "Value '%s' does not match expected pattern." % val,
        )
    if enum_values is not None and val not in enum_values:
        add_error(
            "SCHEMA_INVALID",
            "%s.%s" % (location, key),
            "Value '%s' must be one of %s." % (val, ", ".join(enum_values)),
        )
    return val


def _check_required_bool(
    obj: Dict[str, Any], key: str, location: str, add_error: Any
) -> Optional[bool]:
    """Validate a required boolean field."""
    if key not in obj:
        add_error("SCHEMA_INVALID", location, "Missing required field '%s'." % key)
        return None
    val = obj[key]
    if not isinstance(val, bool):
        add_error("SCHEMA_INVALID", "%s.%s" % (location, key), "Expected boolean.")
        return None
    return val


def _check_required_str_list(
    obj: Dict[str, Any], key: str, location: str, add_error: Any, min_items: int = 0
) -> Optional[List[str]]:
    """Validate a required array of strings."""
    if key not in obj:
        add_error("SCHEMA_INVALID", location, "Missing required field '%s'." % key)
        return None
    val = obj[key]
    if not _is_str_list(val):
        add_error("SCHEMA_INVALID", "%s.%s" % (location, key), "Expected array of strings.")
        return None
    if len(val) < min_items:
        add_error(
            "SCHEMA_INVALID",
            "%s.%s" % (location, key),
            "Array must have at least %d item(s)." % min_items,
        )
    return val


def _record_unique_id(
    seen: Set[str], item_id: Optional[str], location: str, add_error: Any
) -> None:
    """Flag duplicate identifiers within a section."""
    if not item_id:
        return
    if item_id in seen:
        add_error("SCHEMA_INVALID", location, "Duplicate identifier '%s'." % item_id)
    else:
        seen.add(item_id)


def _validate_resume_and_request(pkg: Dict[str, Any], work_class: Optional[str], add_error: Any) -> None:
    """Validate resume_test (including Class S D-UP-04) and original_request."""
    resume = pkg.get("resume_test")
    if isinstance(resume, dict):
        resumable = _check_required_bool(
            resume, "resumable_from_request_and_diff", "$.resume_test", add_error
        )
        risk_items = _check_required_str_list(
            resume, "high_risk_items", "$.resume_test", add_error
        )
        _check_required_str(resume, "rationale", "$.resume_test", add_error)
        if work_class == "S":
            if resumable is False or (isinstance(risk_items, list) and len(risk_items) > 0):
                add_error(
                    "SCHEMA_INVALID",
                    "$.resume_test",
                    "Class S requires resumable_from_request_and_diff=true and empty high_risk_items (D-UP-04).",
                )
    elif "resume_test" in pkg:
        add_error("SCHEMA_INVALID", "$.resume_test", "Expected object.")

    orig = pkg.get("original_request")
    if isinstance(orig, dict):
        _check_required_str(
            orig, "l1_id", "$.original_request", add_error, pattern=RE_L1_ID
        )
        _check_required_str(orig, "date", "$.original_request", add_error, min_len=10)
        _check_required_str(orig, "channel", "$.original_request", add_error)
        _check_required_str(orig, "verbatim", "$.original_request", add_error)
        amendments = orig.get("amendments")
        if "amendments" not in orig:
            add_error("SCHEMA_INVALID", "$.original_request", "Missing required field 'amendments'.")
        elif not isinstance(amendments, list):
            add_error("SCHEMA_INVALID", "$.original_request.amendments", "Expected array.")
        else:
            seen_amend: Set[str] = set()
            for idx, item in enumerate(amendments):
                loc = "$.original_request.amendments[%d]" % idx
                if not isinstance(item, dict):
                    add_error("SCHEMA_INVALID", loc, "Expected object.")
                    continue
                aid = _check_required_str(item, "id", loc, add_error, pattern=RE_AMENDMENT_ID)
                _record_unique_id(seen_amend, aid, "%s.id" % loc, add_error)
                _check_required_str(item, "date", loc, add_error, min_len=10)
                _check_required_str(item, "channel", loc, add_error)
                _check_required_str(item, "verbatim", loc, add_error)
    elif "original_request" in pkg:
        add_error("SCHEMA_INVALID", "$.original_request", "Expected object.")


def _validate_discovery_sections(pkg: Dict[str, Any], add_error: Any) -> None:
    """Validate as_is_inventory, hot_spots, spikes, requirements, out_of_scope, flows, rules, pbis."""
    as_is = pkg.get("as_is_inventory")
    if isinstance(as_is, list):
        for idx, item in enumerate(as_is):
            loc = "$.as_is_inventory[%d]" % idx
            if not isinstance(item, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            _check_required_str(item, "id", loc, add_error)
            _check_required_str(item, "path", loc, add_error)
            _check_required_str(item, "summary", loc, add_error)
            if "line" not in item:
                add_error("SCHEMA_INVALID", loc, "Missing required field 'line'.")
            elif not _is_int(item["line"]) or item["line"] < 1:
                add_error("SCHEMA_INVALID", "%s.line" % loc, "Expected integer >= 1.")
    elif "as_is_inventory" in pkg:
        add_error("SCHEMA_INVALID", "$.as_is_inventory", "Expected array.")

    hot_spots = pkg.get("hot_spots")
    if isinstance(hot_spots, list):
        for idx, item in enumerate(hot_spots):
            loc = "$.hot_spots[%d]" % idx
            if not isinstance(item, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            _check_required_str(item, "id", loc, add_error, pattern=RE_HOT_SPOT_ID)
            _check_required_str(item, "question", loc, add_error)
            _check_required_str(item, "owner", loc, add_error)
            sev = _check_required_str(item, "severity", loc, add_error, enum_values=HOT_SPOT_SEVERITIES)
            status = _check_required_str(item, "status", loc, add_error, enum_values=HOT_SPOT_STATUSES)
            if "resolution" in item and not isinstance(item["resolution"], str):
                add_error("SCHEMA_INVALID", "%s.resolution" % loc, "Expected string.")
            if sev == "BLOCKING" and status == "DEFERRED":
                add_error(
                    "SCHEMA_INVALID",
                    loc,
                    "BLOCKING hot spot status cannot be DEFERRED.",
                )
    elif "hot_spots" in pkg:
        add_error("SCHEMA_INVALID", "$.hot_spots", "Expected array.")

    spikes = pkg.get("spikes")
    if isinstance(spikes, list):
        for idx, item in enumerate(spikes):
            loc = "$.spikes[%d]" % idx
            if not isinstance(item, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            _check_required_str(item, "exp_id", loc, add_error, pattern=RE_EXP_ID)
            _check_required_str(item, "obs_id", loc, add_error, pattern=RE_OBS_ID)
            mode = _check_required_str(item, "mode", loc, add_error, enum_values=SPIKE_MODES)
            _check_required_str(item, "question", loc, add_error)
            _check_required_str(item, "budget", loc, add_error)
            _check_required_str(item, "finding", loc, add_error)
            _check_required_bool(item, "code_discarded", loc, add_error)
            if "gate_ref" in item and item["gate_ref"] is not None and not isinstance(item["gate_ref"], str):
                add_error("SCHEMA_INVALID", "%s.gate_ref" % loc, "Expected string or null.")
            if mode == "throwaway_code_spike":
                gate_ref = item.get("gate_ref")
                if not _is_nonempty_str(gate_ref):
                    add_error(
                        "SCHEMA_INVALID",
                        "%s.gate_ref" % loc,
                        "throwaway_code_spike requires a non-empty gate_ref.",
                    )
    elif "spikes" in pkg:
        add_error("SCHEMA_INVALID", "$.spikes", "Expected array.")

    reqs = pkg.get("requirements")
    if isinstance(reqs, list):
        seen_req: Set[str] = set()
        for idx, item in enumerate(reqs):
            loc = "$.requirements[%d]" % idx
            if not isinstance(item, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            rid = _check_required_str(item, "id", loc, add_error, pattern=RE_REQ_ID)
            _record_unique_id(seen_req, rid, "%s.id" % loc, add_error)
            _check_required_str(item, "source_quote_id", loc, add_error, pattern=RE_SOURCE_QUOTE_ID)
            _check_required_str(item, "ears_text", loc, add_error)
            _check_required_str(item, "priority", loc, add_error, enum_values=PRIORITIES)
    elif "requirements" in pkg:
        add_error("SCHEMA_INVALID", "$.requirements", "Expected array.")

    oos = pkg.get("out_of_scope")
    if isinstance(oos, list):
        for idx, item in enumerate(oos):
            loc = "$.out_of_scope[%d]" % idx
            if not isinstance(item, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            _check_required_str(item, "id", loc, add_error, pattern=RE_OOS_ID)
            _check_required_str(item, "statement", loc, add_error)
            _check_required_str(item, "reason", loc, add_error)
    elif "out_of_scope" in pkg:
        add_error("SCHEMA_INVALID", "$.out_of_scope", "Expected array.")

    flows = pkg.get("business_flows")
    if isinstance(flows, list):
        seen_fl: Set[str] = set()
        for idx, item in enumerate(flows):
            loc = "$.business_flows[%d]" % idx
            if not isinstance(item, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            fid = _check_required_str(item, "id", loc, add_error, pattern=RE_FLOW_ID)
            _record_unique_id(seen_fl, fid, "%s.id" % loc, add_error)
            _check_required_str(item, "title", loc, add_error)
            for key in ("actors", "commands", "domain_events", "main_steps"):
                _check_required_str_list(item, key, loc, add_error)
            for opt_key in ("policies", "alternate_flows", "exception_flows"):
                if opt_key in item and not _is_str_list(item[opt_key]):
                    add_error("SCHEMA_INVALID", "%s.%s" % (loc, opt_key), "Expected array of strings.")
            _check_required_str(item, "origen", loc, add_error, enum_values=FLOW_ORIGENS)
            if "origen_detail" in item:
                od = item["origen_detail"]
                if not _is_trimmed_nonempty_str(od) or "\n" in od or "\r" in od:
                    add_error(
                        "SCHEMA_INVALID",
                        "%s.origen_detail" % loc,
                        "Expected single-line non-empty string.",
                    )
    elif "business_flows" in pkg:
        add_error("SCHEMA_INVALID", "$.business_flows", "Expected array.")

    rules = pkg.get("business_rules")
    if isinstance(rules, list):
        seen_br: Set[str] = set()
        for idx, item in enumerate(rules):
            loc = "$.business_rules[%d]" % idx
            if not isinstance(item, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            bid = _check_required_str(item, "id", loc, add_error, pattern=RE_RULE_ID)
            _record_unique_id(seen_br, bid, "%s.id" % loc, add_error)
            _check_required_str(item, "description", loc, add_error)
            _check_required_str_list(item, "req_ids", loc, add_error)
    elif "business_rules" in pkg:
        add_error("SCHEMA_INVALID", "$.business_rules", "Expected array.")

    pbis = pkg.get("pbi_drafts")
    if isinstance(pbis, list):
        seen_pbi: Set[str] = set()
        for idx, item in enumerate(pbis):
            loc = "$.pbi_drafts[%d]" % idx
            if not isinstance(item, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            pid = _check_required_str(item, "id", loc, add_error, pattern=RE_PBI_ID)
            _record_unique_id(seen_pbi, pid, "%s.id" % loc, add_error)
            for key in ("title", "actor", "want", "so_that", "why"):
                _check_required_str(item, key, loc, add_error)
            for key in ("flow_ids", "rule_ids", "ac_ids"):
                _check_required_str_list(item, key, loc, add_error)
    elif "pbi_drafts" in pkg:
        add_error("SCHEMA_INVALID", "$.pbi_drafts", "Expected array.")


def _validate_domain_and_fsm_schemas(
    pkg: Dict[str, Any], work_class: Optional[str], add_error: Any
) -> None:
    """Validate domain_data_model, state_machines, and decision_tables schemas."""
    ddm = pkg.get("domain_data_model")
    has_destructive_backfill = False
    if isinstance(ddm, dict):
        ul = ddm.get("ubiquitous_language")
        if "ubiquitous_language" not in ddm:
            add_error("SCHEMA_INVALID", "$.domain_data_model", "Missing required field 'ubiquitous_language'.")
        elif not isinstance(ul, list):
            add_error("SCHEMA_INVALID", "$.domain_data_model.ubiquitous_language", "Expected array.")
        else:
            for idx, item in enumerate(ul):
                loc = "$.domain_data_model.ubiquitous_language[%d]" % idx
                if not isinstance(item, dict):
                    add_error("SCHEMA_INVALID", loc, "Expected object.")
                    continue
                for key in ("term", "definition", "owner_context"):
                    _check_required_str(item, key, loc, add_error)

        cmap = ddm.get("context_map")
        if "context_map" not in ddm:
            add_error("SCHEMA_INVALID", "$.domain_data_model", "Missing required field 'context_map'.")
        elif not isinstance(cmap, list):
            add_error("SCHEMA_INVALID", "$.domain_data_model.context_map", "Expected array.")
        else:
            for idx, item in enumerate(cmap):
                loc = "$.domain_data_model.context_map[%d]" % idx
                if not isinstance(item, dict):
                    add_error("SCHEMA_INVALID", loc, "Expected object.")
                    continue
                _check_required_str(item, "context", loc, add_error)
                _check_required_str(item, "relationship", loc, add_error)
                _check_required_str(item, "ownership", loc, add_error, enum_values=CONTEXT_OWNERSHIPS)
                _check_required_str(item, "composition_strategy", loc, add_error)
                if "target_entity" in item and not _is_trimmed_nonempty_str(item["target_entity"]):
                    add_error(
                        "SCHEMA_INVALID",
                        "%s.target_entity" % loc,
                        "Expected non-empty string.",
                    )

        entities = ddm.get("entities")
        if "entities" not in ddm:
            add_error("SCHEMA_INVALID", "$.domain_data_model", "Missing required field 'entities'.")
        elif not isinstance(entities, list):
            add_error("SCHEMA_INVALID", "$.domain_data_model.entities", "Expected array.")
        else:
            seen_ent: Set[str] = set()
            seen_inv: Set[str] = set()
            for idx, ent in enumerate(entities):
                loc = "$.domain_data_model.entities[%d]" % idx
                if not isinstance(ent, dict):
                    add_error("SCHEMA_INVALID", loc, "Expected object.")
                    continue
                eid = _check_required_str(ent, "id", loc, add_error, pattern=RE_ENTITY_ID)
                _record_unique_id(seen_ent, eid, "%s.id" % loc, add_error)
                _check_required_str(ent, "name", loc, add_error)
                _check_required_str(ent, "role", loc, add_error, enum_values=ENTITY_ROLES)
                _check_required_str(ent, "write_owner", loc, add_error)
                _check_required_str(ent, "tenant_policy", loc, add_error, enum_values=TENANT_POLICIES)
                mig = _check_required_str(
                    ent, "migration_class", loc, add_error, enum_values=MIGRATION_CLASSES
                )
                if mig == "destructive_backfill_required":
                    has_destructive_backfill = True

                mfields = ent.get("mutable_fields")
                if "mutable_fields" not in ent:
                    add_error("SCHEMA_INVALID", loc, "Missing required field 'mutable_fields'.")
                elif not isinstance(mfields, list):
                    add_error("SCHEMA_INVALID", "%s.mutable_fields" % loc, "Expected array.")
                else:
                    for m_idx, mf in enumerate(mfields):
                        mloc = "%s.mutable_fields[%d]" % (loc, m_idx)
                        if not isinstance(mf, dict):
                            add_error("SCHEMA_INVALID", mloc, "Expected object.")
                            continue
                        _check_required_str(mf, "field", mloc, add_error)
                        _check_required_str(mf, "write_owner", mloc, add_error)

                fields = ent.get("fields")
                if "fields" not in ent:
                    add_error("SCHEMA_INVALID", loc, "Missing required field 'fields'.")
                elif not isinstance(fields, list):
                    add_error("SCHEMA_INVALID", "%s.fields" % loc, "Expected array.")
                else:
                    for f_idx, fld in enumerate(fields):
                        floc = "%s.fields[%d]" % (loc, f_idx)
                        if not isinstance(fld, dict):
                            add_error("SCHEMA_INVALID", floc, "Expected object.")
                            continue
                        _check_required_str(fld, "name", floc, add_error)
                        _check_required_str(fld, "logical_type", floc, add_error)
                        _check_required_bool(fld, "nullable", floc, add_error)
                        _check_required_str_list(fld, "constraints", floc, add_error)
                        _check_required_str(
                            fld,
                            "cross_aggregate_strategy",
                            floc,
                            add_error,
                            enum_values=CROSS_AGG_STRATEGIES,
                        )

                invs = ent.get("invariants")
                if "invariants" not in ent:
                    add_error("SCHEMA_INVALID", loc, "Missing required field 'invariants'.")
                elif not isinstance(invs, list):
                    add_error("SCHEMA_INVALID", "%s.invariants" % loc, "Expected array.")
                else:
                    for i_idx, inv in enumerate(invs):
                        iloc = "%s.invariants[%d]" % (loc, i_idx)
                        if not isinstance(inv, dict):
                            add_error("SCHEMA_INVALID", iloc, "Expected object.")
                            continue
                        iid = _check_required_str(inv, "id", iloc, add_error, pattern=RE_INV_ID)
                        _record_unique_id(seen_inv, iid, "%s.id" % iloc, add_error)
                        _check_required_str(inv, "rule_id", iloc, add_error, min_len=0)
                        _check_required_str(inv, "expression", iloc, add_error)
                        _check_required_str(inv, "write_owner", iloc, add_error)
    elif "domain_data_model" in pkg:
        add_error("SCHEMA_INVALID", "$.domain_data_model", "Expected object.")

    if has_destructive_backfill:
        if work_class not in ("L", "IRREVERSIBLE"):
            add_error(
                "SCHEMA_INVALID",
                "$.work_class",
                "destructive_backfill_required requires work_class L or IRREVERSIBLE.",
            )
        adrs = pkg.get("adrs")
        valid_adrs = (
            isinstance(adrs, list)
            and any(
                isinstance(a, dict)
                and isinstance(a.get("id"), str)
                and RE_ADR_ID.match(a["id"])
                for a in adrs
            )
        )
        if not valid_adrs:
            add_error(
                "SCHEMA_INVALID",
                "$.adrs",
                "destructive_backfill_required requires a linked ADR-* entry.",
            )

    fsms = pkg.get("state_machines")
    if isinstance(fsms, list):
        seen_fsm: Set[str] = set()
        seen_tr: Set[str] = set()
        for idx, fsm in enumerate(fsms):
            loc = "$.state_machines[%d]" % idx
            if not isinstance(fsm, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            fsm_id = _check_required_str(fsm, "id", loc, add_error, pattern=RE_FSM_ID)
            _record_unique_id(seen_fsm, fsm_id, "%s.id" % loc, add_error)
            _check_required_str(fsm, "entity_id", loc, add_error, pattern=RE_ENTITY_ID)
            init_state = _check_required_str(fsm, "initial_state", loc, add_error)

            states = fsm.get("states")
            state_names: Set[str] = set()
            if "states" not in fsm:
                add_error("SCHEMA_INVALID", loc, "Missing required field 'states'.")
            elif not isinstance(states, list) or len(states) < 1:
                add_error("SCHEMA_INVALID", "%s.states" % loc, "Expected non-empty array.")
            else:
                for s_idx, st in enumerate(states):
                    sloc = "%s.states[%d]" % (loc, s_idx)
                    if not isinstance(st, dict):
                        add_error("SCHEMA_INVALID", sloc, "Expected object.")
                        continue
                    sname = _check_required_str(st, "name", sloc, add_error)
                    if sname:
                        state_names.add(sname)
                    _check_required_bool(st, "terminal", sloc, add_error)
                if init_state and init_state not in state_names:
                    add_error(
                        "SCHEMA_INVALID",
                        "%s.initial_state" % loc,
                        "initial_state '%s' does not exist in states[]." % init_state,
                    )

            transitions = fsm.get("transitions")
            if "transitions" not in fsm:
                add_error("SCHEMA_INVALID", loc, "Missing required field 'transitions'.")
            elif not isinstance(transitions, list):
                add_error("SCHEMA_INVALID", "%s.transitions" % loc, "Expected array.")
            else:
                for t_idx, tr in enumerate(transitions):
                    tloc = "%s.transitions[%d]" % (loc, t_idx)
                    if not isinstance(tr, dict):
                        add_error("SCHEMA_INVALID", tloc, "Expected object.")
                        continue
                    tid = _check_required_str(tr, "id", tloc, add_error, pattern=RE_TR_ID)
                    _record_unique_id(seen_tr, tid, "%s.id" % tloc, add_error)
                    _check_required_str(tr, "from", tloc, add_error)
                    _check_required_str(tr, "to", tloc, add_error)
                    _check_required_str(tr, "event", tloc, add_error)
                    _check_required_str(tr, "guard", tloc, add_error, min_len=0)
                    _check_required_str(tr, "actor", tloc, add_error, min_len=0)
                    _check_required_str(tr, "permission", tloc, add_error, min_len=0)
                    _check_required_str_list(tr, "effects", tloc, add_error)
                    _check_required_str_list(tr, "rule_ids", tloc, add_error)
                    if "cascade_target" in tr and tr["cascade_target"] is not None:
                        ct = tr["cascade_target"]
                        ct_loc = "%s.cascade_target" % tloc
                        if not isinstance(ct, dict):
                            add_error("SCHEMA_INVALID", ct_loc, "Expected object or null.")
                        else:
                            _check_required_str(ct, "fsm_id", ct_loc, add_error)
                            _check_required_str(ct, "event", ct_loc, add_error)

            prohibited = fsm.get("prohibited_transitions")
            if "prohibited_transitions" not in fsm:
                add_error("SCHEMA_INVALID", loc, "Missing required field 'prohibited_transitions'.")
            elif not isinstance(prohibited, list):
                add_error("SCHEMA_INVALID", "%s.prohibited_transitions" % loc, "Expected array.")
            else:
                for p_idx, pt in enumerate(prohibited):
                    ploc = "%s.prohibited_transitions[%d]" % (loc, p_idx)
                    if not isinstance(pt, dict):
                        add_error("SCHEMA_INVALID", ploc, "Expected object.")
                        continue
                    _check_required_str(pt, "from", ploc, add_error)
                    _check_required_str(pt, "to", ploc, add_error)
                    _check_required_str(pt, "reason", ploc, add_error)
                    _check_required_str(pt, "negative_ac_id", ploc, add_error, min_len=0)
    elif "state_machines" in pkg:
        add_error("SCHEMA_INVALID", "$.state_machines", "Expected array.")

    if "decision_tables" in pkg:
        dts = pkg["decision_tables"]
        if not isinstance(dts, list):
            add_error("SCHEMA_INVALID", "$.decision_tables", "Expected array.")
        else:
            seen_dt: Set[str] = set()
            for idx, dt in enumerate(dts):
                loc = "$.decision_tables[%d]" % idx
                if not isinstance(dt, dict):
                    add_error("SCHEMA_INVALID", loc, "Expected object.")
                    continue
                did = _check_required_str(dt, "id", loc, add_error, pattern=RE_DT_ID)
                _record_unique_id(seen_dt, did, "%s.id" % loc, add_error)
                _check_required_str(dt, "rule_id", loc, add_error, min_len=0)
                _check_required_str_list(dt, "inputs", loc, add_error)
                rows = dt.get("rows")
                if "rows" not in dt:
                    add_error("SCHEMA_INVALID", loc, "Missing required field 'rows'.")
                elif not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows):
                    add_error("SCHEMA_INVALID", "%s.rows" % loc, "Expected array of objects.")


def _validate_contracts_and_delivery_schemas(
    pkg: Dict[str, Any], work_class: Optional[str], add_error: Any
) -> None:
    """Validate contracts_and_ui, acceptance_criteria, adrs, operating_envelope, slices, closure_targets."""
    cui = pkg.get("contracts_and_ui")
    if isinstance(cui, dict):
        ops = cui.get("api_operations")
        if "api_operations" not in cui:
            add_error("SCHEMA_INVALID", "$.contracts_and_ui", "Missing required field 'api_operations'.")
        elif not isinstance(ops, list):
            add_error("SCHEMA_INVALID", "$.contracts_and_ui.api_operations", "Expected array.")
        else:
            seen_op: Set[str] = set()
            for idx, op in enumerate(ops):
                loc = "$.contracts_and_ui.api_operations[%d]" % idx
                if not isinstance(op, dict):
                    add_error("SCHEMA_INVALID", loc, "Expected object.")
                    continue
                oid = _check_required_str(op, "id", loc, add_error, pattern=RE_OP_ID)
                _record_unique_id(seen_op, oid, "%s.id" % loc, add_error)
                _check_required_str(op, "method", loc, add_error, enum_values=HTTP_METHODS)
                _check_required_str(op, "route", loc, add_error)
                _check_required_bool(op, "mutating", loc, add_error)
                _check_required_str(op, "command_or_query", loc, add_error)
                _check_required_str(op, "permission", loc, add_error, min_len=0)
                for key in (
                    "req_ids",
                    "rule_ids",
                    "fsm_transition_ids",
                    "request_fields",
                    "response_fields",
                    "error_codes",
                ):
                    _check_required_str_list(op, key, loc, add_error)

        evts = cui.get("event_contracts")
        if "event_contracts" not in cui:
            add_error("SCHEMA_INVALID", "$.contracts_and_ui", "Missing required field 'event_contracts'.")
        elif not isinstance(evts, list):
            add_error("SCHEMA_INVALID", "$.contracts_and_ui.event_contracts", "Expected array.")
        else:
            seen_evt: Set[str] = set()
            for idx, evt in enumerate(evts):
                loc = "$.contracts_and_ui.event_contracts[%d]" % idx
                if not isinstance(evt, dict):
                    add_error("SCHEMA_INVALID", loc, "Expected object.")
                    continue
                evid = _check_required_str(evt, "id", loc, add_error, pattern=RE_EVT_ID)
                _record_unique_id(seen_evt, evid, "%s.id" % loc, add_error)
                _check_required_str(evt, "name", loc, add_error)
                _check_required_str(evt, "producer_entity_id", loc, add_error, min_len=0)
                _check_required_str_list(evt, "payload_fields", loc, add_error)
                _check_required_str_list(evt, "consumers", loc, add_error)

        screens = cui.get("ux_screens")
        if "ux_screens" not in cui:
            add_error("SCHEMA_INVALID", "$.contracts_and_ui", "Missing required field 'ux_screens'.")
        elif not isinstance(screens, list):
            add_error("SCHEMA_INVALID", "$.contracts_and_ui.ux_screens", "Expected array.")
        else:
            seen_ui: Set[str] = set()
            for idx, scr in enumerate(screens):
                loc = "$.contracts_and_ui.ux_screens[%d]" % idx
                if not isinstance(scr, dict):
                    add_error("SCHEMA_INVALID", loc, "Expected object.")
                    continue
                uid = _check_required_str(scr, "id", loc, add_error, pattern=RE_UI_ID)
                _record_unique_id(seen_ui, uid, "%s.id" % loc, add_error)
                _check_required_str(scr, "route", loc, add_error)
                _check_required_str(scr, "archetype", loc, add_error, enum_values=UX_ARCHETYPES)
                _check_required_str(scr, "archetype_rationale", loc, add_error)
                mstates = _check_required_str_list(scr, "mandatory_states", loc, add_error)
                for opt_key in ("pickers", "form_validations"):
                    if opt_key in scr and not _is_str_list(scr[opt_key]):
                        add_error("SCHEMA_INVALID", "%s.%s" % (loc, opt_key), "Expected array of strings.")

                has_confirm_action = False
                actions = scr.get("actions")
                if "actions" not in scr:
                    add_error("SCHEMA_INVALID", loc, "Missing required field 'actions'.")
                elif not isinstance(actions, list):
                    add_error("SCHEMA_INVALID", "%s.actions" % loc, "Expected array.")
                else:
                    for a_idx, act in enumerate(actions):
                        aloc = "%s.actions[%d]" % (loc, a_idx)
                        if not isinstance(act, dict):
                            add_error("SCHEMA_INVALID", aloc, "Expected object.")
                            continue
                        _check_required_str(act, "id", aloc, add_error)
                        _check_required_str(act, "label", aloc, add_error)
                        _check_required_bool(act, "mutating", aloc, add_error)
                        _check_required_str(act, "operation_id", aloc, add_error)
                        _check_required_str_list(act, "allowed_fsm_states", aloc, add_error)
                        _check_required_str(act, "permission", aloc, add_error, min_len=0)
                        _check_required_bool(act, "allowed_in_aggregated_view", aloc, add_error)
                        if "pickers" in act and not _is_str_list(act["pickers"]):
                            add_error("SCHEMA_INVALID", "%s.pickers" % aloc, "Expected array of strings.")
                        if "confirmation_required" in act:
                            if not isinstance(act["confirmation_required"], bool):
                                add_error("SCHEMA_INVALID", "%s.confirmation_required" % aloc, "Expected boolean.")
                            elif act["confirmation_required"]:
                                has_confirm_action = True

                if isinstance(mstates, list):
                    for req_state in ("loading", "empty", "error", "read_only"):
                        if req_state not in mstates:
                            add_error(
                                "SCHEMA_INVALID",
                                "%s.mandatory_states" % loc,
                                "Missing mandatory UI state '%s'." % req_state,
                            )
                    if has_confirm_action and "destructive_confirm" not in mstates:
                        add_error(
                            "SCHEMA_INVALID",
                            "%s.mandatory_states" % loc,
                            "Action with confirmation_required=true requires 'destructive_confirm' state.",
                        )

                ds_gap = scr.get("design_system_gap")
                if "design_system_gap" not in scr:
                    add_error("SCHEMA_INVALID", loc, "Missing required field 'design_system_gap'.")
                elif not isinstance(ds_gap, dict):
                    add_error("SCHEMA_INVALID", "%s.design_system_gap" % loc, "Expected object.")
                else:
                    dloc = "%s.design_system_gap" % loc
                    _check_required_bool(ds_gap, "has_gap", dloc, add_error)
                    _check_required_bool(ds_gap, "proposal_required", dloc, add_error)
                    _check_required_str(ds_gap, "notes", dloc, add_error, min_len=0)
    elif "contracts_and_ui" in pkg:
        add_error("SCHEMA_INVALID", "$.contracts_and_ui", "Expected object.")

    acs = pkg.get("acceptance_criteria")
    if isinstance(acs, list):
        seen_ac: Set[str] = set()
        for idx, item in enumerate(acs):
            loc = "$.acceptance_criteria[%d]" % idx
            if not isinstance(item, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            acid = _check_required_str(item, "id", loc, add_error, pattern=RE_AC_ID)
            _record_unique_id(seen_ac, acid, "%s.id" % loc, add_error)
            _check_required_str(item, "kind", loc, add_error, enum_values=AC_KINDS)
            for key in ("given", "when", "then"):
                _check_required_str(item, key, loc, add_error)
            _check_required_str_list(item, "req_ids", loc, add_error)
            _check_required_str_list(item, "rule_ids", loc, add_error)
    elif "acceptance_criteria" in pkg:
        add_error("SCHEMA_INVALID", "$.acceptance_criteria", "Expected array.")

    adrs = pkg.get("adrs")
    if isinstance(adrs, list):
        seen_adr: Set[str] = set()
        for idx, item in enumerate(adrs):
            loc = "$.adrs[%d]" % idx
            if not isinstance(item, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            adr_id = _check_required_str(item, "id", loc, add_error, pattern=RE_ADR_ID)
            _record_unique_id(seen_adr, adr_id, "%s.id" % loc, add_error)
            _check_required_str(item, "title", loc, add_error)
            _check_required_str(item, "status", loc, add_error, enum_values=ADR_STATUSES)
            _check_required_str(item, "context", loc, add_error)
            _check_required_str(item, "decision", loc, add_error)
            _check_required_str_list(item, "alternatives", loc, add_error, min_items=2)
            _check_required_str_list(item, "consequences", loc, add_error)
    elif "adrs" in pkg:
        add_error("SCHEMA_INVALID", "$.adrs", "Expected array.")

    if work_class in ("L", "IRREVERSIBLE") and "operating_envelope" not in pkg:
        add_error(
            "SCHEMA_INVALID",
            "$.operating_envelope",
            "operating_envelope is required for work_class %s." % work_class,
        )
    if "operating_envelope" in pkg:
        env = pkg["operating_envelope"]
        if not isinstance(env, dict):
            add_error("SCHEMA_INVALID", "$.operating_envelope", "Expected object.")
        else:
            _check_required_str_list(env, "design_assumptions", "$.operating_envelope", add_error)
            _check_required_str_list(env, "out_of_envelope_signals", "$.operating_envelope", add_error)
            _check_required_str(env, "minimal_risk_condition", "$.operating_envelope", add_error, min_len=0)
            fps = env.get("fitness_patterns")
            if "fitness_patterns" not in env:
                add_error("SCHEMA_INVALID", "$.operating_envelope", "Missing required field 'fitness_patterns'.")
            elif not isinstance(fps, list):
                add_error("SCHEMA_INVALID", "$.operating_envelope.fitness_patterns", "Expected array.")
            else:
                for idx, fp in enumerate(fps):
                    floc = "$.operating_envelope.fitness_patterns[%d]" % idx
                    if not isinstance(fp, dict):
                        add_error("SCHEMA_INVALID", floc, "Expected object.")
                        continue
                    for key in ("element", "rationale", "criterion"):
                        _check_required_str(fp, key, floc, add_error, min_len=0)

    slices = pkg.get("slices")
    if isinstance(slices, list):
        seen_sl: Set[str] = set()
        for idx, sl in enumerate(slices):
            loc = "$.slices[%d]" % idx
            if not isinstance(sl, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            sid = _check_required_str(sl, "id", loc, add_error, pattern=RE_SLICE_ID)
            _record_unique_id(seen_sl, sid, "%s.id" % loc, add_error)
            _check_required_str(sl, "title", loc, add_error)
            _check_required_str(sl, "work_class", loc, add_error, enum_values=WORK_CLASSES)
            _check_required_str(sl, "pbi_id", loc, add_error, min_len=0)
            for key in ("depends_on", "req_ids", "entity_ids", "operation_ids", "screen_ids", "ac_ids"):
                _check_required_str_list(sl, key, loc, add_error)
            if "adr_ids" in sl and not _is_str_list(sl["adr_ids"]):
                add_error("SCHEMA_INVALID", "%s.adr_ids" % loc, "Expected array of strings.")
            if "requires_design_change_proposal" in sl and not isinstance(
                sl["requires_design_change_proposal"], bool
            ):
                add_error(
                    "SCHEMA_INVALID",
                    "%s.requires_design_change_proposal" % loc,
                    "Expected boolean.",
                )
    elif "slices" in pkg:
        add_error("SCHEMA_INVALID", "$.slices", "Expected array.")

    closure = pkg.get("closure_targets")
    covered_sources: Set[str] = set()
    if isinstance(closure, list):
        for idx, item in enumerate(closure):
            loc = "$.closure_targets[%d]" % idx
            if not isinstance(item, dict):
                add_error("SCHEMA_INVALID", loc, "Expected object.")
                continue
            src_id = _check_required_str(item, "source_id", loc, add_error)
            if src_id:
                covered_sources.add(src_id)
            home_type = _check_required_str(
                item, "home_type", loc, add_error, enum_values=CLOSURE_HOME_TYPES
            )
            pointer = _check_required_str(item, "pointer", loc, add_error)
            if home_type == "none" and isinstance(pointer, str):
                trimmed = pointer.strip()
                if len(trimmed) < 12 or trimmed.lower() in BARE_CLOSURE_POINTERS:
                    add_error(
                        "SCHEMA_INVALID",
                        "%s.pointer" % loc,
                        "home_type 'none' requires justification pointer >= 12 chars (not bare placeholder).",
                    )
    elif "closure_targets" in pkg:
        add_error("SCHEMA_INVALID", "$.closure_targets", "Expected array.")

    # Completeness rule: every REQ-*, BR-*, and INV-* requires a closure_targets[] row.
    expected_closure_ids: List[Tuple[str, str]] = []
    for idx, req in enumerate(pkg.get("requirements") if isinstance(pkg.get("requirements"), list) else []):
        if isinstance(req, dict) and _is_nonempty_str(req.get("id")):
            expected_closure_ids.append((req["id"], "$.requirements[%d]" % idx))
    for idx, rule in enumerate(pkg.get("business_rules") if isinstance(pkg.get("business_rules"), list) else []):
        if isinstance(rule, dict) and _is_nonempty_str(rule.get("id")):
            expected_closure_ids.append((rule["id"], "$.business_rules[%d]" % idx))
    ddm = pkg.get("domain_data_model")
    if isinstance(ddm, dict) and isinstance(ddm.get("entities"), list):
        for e_idx, ent in enumerate(ddm["entities"]):
            if isinstance(ent, dict) and isinstance(ent.get("invariants"), list):
                for i_idx, inv in enumerate(ent["invariants"]):
                    if isinstance(inv, dict) and _is_nonempty_str(inv.get("id")):
                        expected_closure_ids.append(
                            (inv["id"], "$.domain_data_model.entities[%d].invariants[%d]" % (e_idx, i_idx))
                        )
    if isinstance(closure, list):
        for src_id, loc in expected_closure_ids:
            if src_id not in covered_sources:
                add_error(
                    "SCHEMA_INVALID",
                    "$.closure_targets",
                    "Missing closure_targets entry for %s (from %s)." % (src_id, loc),
                )


def validate_schema(pkg: Dict[str, Any], add_error: Any) -> None:
    """Validate design package structure against design-package schemas."""
    for key in REQUIRED_TOP_LEVEL_KEYS:
        if key not in pkg:
            add_error("SCHEMA_INVALID", "$", "Missing required top-level key '%s'." % key)

    _check_required_str(pkg, "schema_version", "$", add_error)
    _check_required_str(pkg, "package_id", "$", add_error, pattern=RE_PACKAGE_ID)
    _check_required_str(pkg, "title", "$", add_error)
    _check_required_str(pkg, "scale", "$", add_error, enum_values=SCALES)
    work_class = _check_required_str(pkg, "work_class", "$", add_error, enum_values=WORK_CLASSES)
    _check_required_str(pkg, "profile", "$", add_error)
    _check_required_str(pkg, "target_ecosystem", "$", add_error)
    if "expected_errors" in pkg and not _is_str_list(pkg["expected_errors"]):
        add_error("SCHEMA_INVALID", "$.expected_errors", "Expected array of strings.")

    _validate_resume_and_request(pkg, work_class, add_error)
    _validate_discovery_sections(pkg, add_error)
    _validate_domain_and_fsm_schemas(pkg, work_class, add_error)
    _validate_contracts_and_delivery_schemas(pkg, work_class, add_error)


def validate_odd_and_discovery(pkg: Dict[str, Any], add_error: Any, add_warning: Any) -> None:
    """Enforce INTENT_CHAIN_BROKEN, BLOCKING_OPEN_QUESTION, SPIKE_NOT_DISCARDED, UNCONFIRMED_BUSINESS_FLOW."""
    valid_quotes: Set[str] = set()
    orig = pkg.get("original_request")
    if isinstance(orig, dict):
        if _is_nonempty_str(orig.get("l1_id")):
            valid_quotes.add(orig["l1_id"])
        amendments = orig.get("amendments")
        if isinstance(amendments, list):
            for item in amendments:
                if isinstance(item, dict) and _is_nonempty_str(item.get("id")):
                    valid_quotes.add(item["id"])

    reqs = pkg.get("requirements")
    if isinstance(reqs, list):
        for idx, req in enumerate(reqs):
            if not isinstance(req, dict):
                continue
            quote_id = req.get("source_quote_id", "")
            if not isinstance(quote_id, str) or quote_id not in valid_quotes:
                add_error(
                    "INTENT_CHAIN_BROKEN",
                    "$.requirements[%d].source_quote_id" % idx,
                    "Requirement '%s' source_quote_id '%s' is missing from original_request."
                    % (req.get("id", "?"), quote_id),
                )

    hot_spots = pkg.get("hot_spots")
    if isinstance(hot_spots, list):
        for idx, hs in enumerate(hot_spots):
            if not isinstance(hs, dict):
                continue
            sev = hs.get("severity")
            status = hs.get("status")
            if sev == "BLOCKING" and status != "RESOLVED":
                add_error(
                    "BLOCKING_OPEN_QUESTION",
                    "$.hot_spots[%d]" % idx,
                    "Blocking hot spot '%s' has unresolved status '%s'."
                    % (hs.get("id", "?"), status),
                )
            elif sev == "NON_BLOCKING" and status in ("POR_DEFINIR", "DEFERRED"):
                add_warning(
                    "NON_BLOCKING_OPEN_QUESTION",
                    "$.hot_spots[%d]" % idx,
                    "Non-blocking hot spot '%s' remains '%s'." % (hs.get("id", "?"), status),
                )

    spikes = pkg.get("spikes")
    if isinstance(spikes, list):
        for idx, sp in enumerate(spikes):
            if not isinstance(sp, dict):
                continue
            if sp.get("mode") == "throwaway_code_spike" and sp.get("code_discarded") is not True:
                add_error(
                    "SPIKE_NOT_DISCARDED",
                    "$.spikes[%d].code_discarded" % idx,
                    "Throwaway code spike '%s' must have code_discarded=true."
                    % sp.get("exp_id", "?"),
                )

    work_class = pkg.get("work_class")
    flows = pkg.get("business_flows")
    if work_class in ("M", "L", "IRREVERSIBLE") and isinstance(flows, list):
        for idx, fl in enumerate(flows):
            if isinstance(fl, dict) and fl.get("origen") == "POR_DEFINIR":
                add_error(
                    "UNCONFIRMED_BUSINESS_FLOW",
                    "$.business_flows[%d].origen" % idx,
                    "Business flow '%s' is unconfirmed (POR_DEFINIR) for work_class %s."
                    % (fl.get("id", "?"), work_class),
                )


def validate_pbi_tech_leak(
    pkg: Dict[str, Any],
    profile: Optional[Dict[str, Any]],
    add_error: Any,
    report_profile_errors: bool = True,
) -> None:
    """Enforce PBI_TECH_LEAK across business-layer prose and PBI-linked ACs."""
    raw_patterns: Any = DEFAULT_PBI_FORBIDDEN_PATTERNS
    if isinstance(profile, dict) and _is_str_list(profile.get("pbi_forbidden_patterns")):
        raw_patterns = profile["pbi_forbidden_patterns"]

    compiled_base: List[Tuple[str, Any]] = []
    for pat in raw_patterns:
        try:
            compiled_base.append((pat, re.compile(pat)))
        except re.error as exc:
            add_error(
                "PROFILE_VIOLATION",
                "profile.pbi_forbidden_patterns",
                "Invalid regex '%s': %s" % (pat, exc),
            )

    compiled_prose_extra: List[Tuple[str, Any]] = []
    if isinstance(profile, dict) and "pbi_prose_forbidden_patterns" in profile:
        raw_prose = profile.get("pbi_prose_forbidden_patterns")
        if not _is_str_list(raw_prose):
            if report_profile_errors:
                add_error(
                    "PROFILE_VIOLATION",
                    "profile.pbi_prose_forbidden_patterns",
                    "Profile field 'pbi_prose_forbidden_patterns' must be an array of strings.",
                )
        if isinstance(raw_prose, list):
            for pat in raw_prose:
                if not isinstance(pat, str):
                    continue
                try:
                    compiled_prose_extra.append((pat, re.compile(pat)))
                except re.error as exc:
                    if report_profile_errors:
                        add_error(
                            "PROFILE_VIOLATION",
                            "profile.pbi_prose_forbidden_patterns",
                            "Invalid regex '%s': %s" % (pat, exc),
                        )

    prose_compiled = compiled_base + compiled_prose_extra

    def _scan_text(text: Any, location: str, patterns: List[Tuple[str, Any]]) -> None:
        if not isinstance(text, str) or not text:
            return
        for pat_str, regex in patterns:
            match = regex.search(text)
            if match:
                add_error(
                    "PBI_TECH_LEAK",
                    location,
                    "Technical token '%s' (pattern '%s') leaked into business artifact."
                    % (match.group(0), pat_str),
                )
                break

    pbi_ac_ids: Set[str] = set()
    pbis = pkg.get("pbi_drafts")
    if isinstance(pbis, list):
        for idx, pbi in enumerate(pbis):
            if not isinstance(pbi, dict):
                continue
            for key in ("title", "actor", "want", "so_that", "why"):
                _scan_text(pbi.get(key), "$.pbi_drafts[%d].%s" % (idx, key), prose_compiled)
            ac_ids = pbi.get("ac_ids")
            if isinstance(ac_ids, list):
                for ac_id in ac_ids:
                    if isinstance(ac_id, str) and ac_id:
                        pbi_ac_ids.add(ac_id)

    reqs = pkg.get("requirements")
    if isinstance(reqs, list):
        for idx, req in enumerate(reqs):
            if isinstance(req, dict):
                _scan_text(req.get("ears_text"), "$.requirements[%d].ears_text" % idx, prose_compiled)

    flows = pkg.get("business_flows")
    if isinstance(flows, list):
        for idx, fl in enumerate(flows):
            if not isinstance(fl, dict):
                continue
            _scan_text(fl.get("title"), "$.business_flows[%d].title" % idx, prose_compiled)
            _scan_text(
                fl.get("origen_detail"),
                "$.business_flows[%d].origen_detail" % idx,
                prose_compiled,
            )
            for list_key in (
                "actors",
                "policies",
                "main_steps",
                "alternate_flows",
                "exception_flows",
            ):
                items = fl.get(list_key)
                if isinstance(items, list):
                    for s_idx, val in enumerate(items):
                        _scan_text(
                            val,
                            "$.business_flows[%d].%s[%d]" % (idx, list_key, s_idx),
                            prose_compiled,
                        )
            for list_key in ("commands", "domain_events"):
                items = fl.get(list_key)
                if isinstance(items, list):
                    for s_idx, val in enumerate(items):
                        _scan_text(
                            val,
                            "$.business_flows[%d].%s[%d]" % (idx, list_key, s_idx),
                            compiled_base,
                        )

    rules = pkg.get("business_rules")
    if isinstance(rules, list):
        for idx, rule in enumerate(rules):
            if isinstance(rule, dict):
                _scan_text(rule.get("description"), "$.business_rules[%d].description" % idx, prose_compiled)

    acs = pkg.get("acceptance_criteria")
    if isinstance(acs, list) and pbi_ac_ids:
        for idx, ac in enumerate(acs):
            if not isinstance(ac, dict):
                continue
            if ac.get("id") not in pbi_ac_ids:
                continue
            for key in ("given", "when", "then"):
                _scan_text(ac.get(key), "$.acceptance_criteria[%d].%s" % (idx, key), prose_compiled)


def validate_domain_ownership(pkg: Dict[str, Any], add_error: Any) -> None:
    """Enforce DOMAIN_WRITE_OWNER_COLLISION across entities, mutable_fields, and invariants."""
    ddm = pkg.get("domain_data_model")
    if not isinstance(ddm, dict):
        return
    entities = ddm.get("entities")
    if not isinstance(entities, list):
        return

    field_claims: Dict[str, Dict[str, str]] = {}
    entity_name_claims: Dict[str, Dict[str, str]] = {}

    for e_idx, ent in enumerate(entities):
        if not isinstance(ent, dict):
            continue
        eloc = "$.domain_data_model.entities[%d]" % e_idx
        ent_owner = ent.get("write_owner")
        ent_name = ent.get("name")
        if _is_trimmed_nonempty_str(ent_name) and _is_trimmed_nonempty_str(ent_owner):
            entity_name_claims.setdefault(ent_name, {})[ent_owner] = eloc

        mfields = ent.get("mutable_fields")
        if isinstance(mfields, list):
            for m_idx, mf in enumerate(mfields):
                if not isinstance(mf, dict):
                    continue
                mloc = "%s.mutable_fields[%d]" % (eloc, m_idx)
                fname = mf.get("field")
                fowner = mf.get("write_owner")
                if (
                    _is_trimmed_nonempty_str(ent_owner)
                    and _is_trimmed_nonempty_str(fowner)
                    and fowner != ent_owner
                ):
                    add_error(
                        "DOMAIN_WRITE_OWNER_COLLISION",
                        mloc,
                        "Mutable field '%s' write_owner '%s' differs from entity write_owner '%s'."
                        % (fname, fowner, ent_owner),
                    )
                if _is_trimmed_nonempty_str(fname) and _is_trimmed_nonempty_str(fowner):
                    field_claims.setdefault(fname, {})[fowner] = mloc

        invs = ent.get("invariants")
        if isinstance(invs, list):
            for i_idx, inv in enumerate(invs):
                if not isinstance(inv, dict):
                    continue
                iloc = "%s.invariants[%d]" % (eloc, i_idx)
                iowner = inv.get("write_owner")
                if (
                    _is_trimmed_nonempty_str(ent_owner)
                    and _is_trimmed_nonempty_str(iowner)
                    and iowner != ent_owner
                ):
                    add_error(
                        "DOMAIN_WRITE_OWNER_COLLISION",
                        iloc,
                        "Invariant '%s' write_owner '%s' differs from entity write_owner '%s'."
                        % (inv.get("id", "?"), iowner, ent_owner),
                    )

    for fname, owners in sorted(field_claims.items()):
        if len(owners) > 1:
            first_loc = sorted(owners.values())[0]
            add_error(
                "DOMAIN_WRITE_OWNER_COLLISION",
                first_loc,
                "Mutable field '%s' has conflicting write_owner claims: %s."
                % (fname, ", ".join(sorted(owners.keys()))),
            )

    for ename, owners in sorted(entity_name_claims.items()):
        if len(owners) > 1:
            first_loc = sorted(owners.values())[0]
            add_error(
                "DOMAIN_WRITE_OWNER_COLLISION",
                first_loc,
                "Entity '%s' has conflicting write_owner claims: %s."
                % (ename, ", ".join(sorted(owners.keys()))),
            )


def validate_state_machines(pkg: Dict[str, Any], add_error: Any) -> None:
    """Enforce all 5 FSM_* error codes across state_machines[]."""
    fsms = pkg.get("state_machines")
    if not isinstance(fsms, list):
        return

    fsm_map: Dict[str, Dict[str, Any]] = {}
    fsm_events: Dict[str, Set[str]] = {}
    for fsm in fsms:
        if isinstance(fsm, dict) and _is_nonempty_str(fsm.get("id")):
            fid = fsm["id"]
            fsm_map[fid] = fsm
            ev_set: Set[str] = set()
            if isinstance(fsm.get("transitions"), list):
                for tr in fsm["transitions"]:
                    if isinstance(tr, dict) and _is_nonempty_str(tr.get("event")):
                        ev_set.add(tr["event"])
            fsm_events[fid] = ev_set

    declared_event_names: Set[str] = set()
    cui = pkg.get("contracts_and_ui")
    if isinstance(cui, dict) and isinstance(cui.get("event_contracts"), list):
        for ev in cui["event_contracts"]:
            if isinstance(ev, dict) and _is_nonempty_str(ev.get("name")):
                declared_event_names.add(ev["name"])

    ac_by_id: Dict[str, Dict[str, Any]] = {}
    if isinstance(pkg.get("acceptance_criteria"), list):
        for ac in pkg["acceptance_criteria"]:
            if isinstance(ac, dict) and _is_nonempty_str(ac.get("id")):
                ac_by_id[ac["id"]] = ac

    for idx, fsm in enumerate(fsms):
        if not isinstance(fsm, dict):
            continue
        loc = "$.state_machines[%d]" % idx
        states = fsm.get("states") if isinstance(fsm.get("states"), list) else []
        transitions = fsm.get("transitions") if isinstance(fsm.get("transitions"), list) else []
        prohibited = (
            fsm.get("prohibited_transitions")
            if isinstance(fsm.get("prohibited_transitions"), list)
            else []
        )

        state_names: Set[str] = set()
        for st in states:
            if isinstance(st, dict) and _is_nonempty_str(st.get("name")):
                state_names.add(st["name"])

        adj: Dict[str, List[str]] = {name: [] for name in state_names}
        outgoing_count: Dict[str, int] = {name: 0 for name in state_names}

        for t_idx, tr in enumerate(transitions):
            if not isinstance(tr, dict):
                continue
            tloc = "%s.transitions[%d]" % (loc, t_idx)
            src = tr.get("from", "")
            dst = tr.get("to", "")
            if isinstance(src, str) and isinstance(dst, str) and src in state_names and dst in state_names:
                adj[src].append(dst)
                outgoing_count[src] += 1

            missing_parts: List[str] = []
            for str_field in ("from", "to", "event", "guard", "actor", "permission"):
                if not _is_trimmed_nonempty_str(tr.get(str_field)):
                    missing_parts.append(str_field)
            if not _is_str_list(tr.get("effects")) or len(tr["effects"]) == 0:
                missing_parts.append("effects")
            if not _is_str_list(tr.get("rule_ids")) or len(tr["rule_ids"]) == 0:
                missing_parts.append("rule_ids")
            if src not in state_names:
                missing_parts.append("valid_from")
            if dst not in state_names:
                missing_parts.append("valid_to")
            if missing_parts:
                add_error(
                    "FSM_TRANSITION_INCOMPLETE",
                    tloc,
                    "Transition '%s' incomplete (%s)."
                    % (tr.get("id", "?"), ", ".join(missing_parts)),
                )

            cascade = tr.get("cascade_target")
            if cascade is not None:
                if not isinstance(cascade, dict):
                    add_error(
                        "FSM_CASCADE_INVALID",
                        "%s.cascade_target" % tloc,
                        "cascade_target must be an object.",
                    )
                else:
                    target_fsm = cascade.get("fsm_id", "")
                    target_ev = cascade.get("event", "")
                    if target_fsm in fsm_map:
                        if target_ev not in fsm_events.get(target_fsm, set()):
                            add_error(
                                "FSM_CASCADE_INVALID",
                                "%s.cascade_target" % tloc,
                                "Target FSM '%s' has no transition event '%s'."
                                % (target_fsm, target_ev),
                            )
                    elif target_ev not in declared_event_names:
                        add_error(
                            "FSM_CASCADE_INVALID",
                            "%s.cascade_target" % tloc,
                            "cascade_target (%s, %s) matches neither local FSM transition nor event_contracts."
                            % (target_fsm, target_ev),
                        )

        init_state = fsm.get("initial_state")
        if isinstance(init_state, str) and init_state in state_names:
            visited: Set[str] = set()
            queue: List[str] = [init_state]
            while queue:
                curr = queue.pop(0)
                if curr in visited:
                    continue
                visited.add(curr)
                for nxt in adj.get(curr, []):
                    if nxt not in visited:
                        queue.append(nxt)
            for s_idx, st in enumerate(states):
                if isinstance(st, dict) and st.get("name") in state_names:
                    sname = st["name"]
                    if sname not in visited:
                        add_error(
                            "FSM_UNREACHABLE_STATE",
                            "%s.states[%d]" % (loc, s_idx),
                            "State '%s' is unreachable from initial_state '%s'."
                            % (sname, init_state),
                        )

        for s_idx, st in enumerate(states):
            if isinstance(st, dict) and st.get("terminal") is False:
                sname = st.get("name")
                if isinstance(sname, str) and outgoing_count.get(sname, 0) == 0:
                    add_error(
                        "FSM_DEAD_END",
                        "%s.states[%d]" % (loc, s_idx),
                        "Non-terminal state '%s' has zero outgoing transitions." % sname,
                    )

        for p_idx, pt in enumerate(prohibited):
            if not isinstance(pt, dict):
                continue
            ploc = "%s.prohibited_transitions[%d]" % (loc, p_idx)
            neg_id = pt.get("negative_ac_id", "")
            ac = ac_by_id.get(neg_id) if isinstance(neg_id, str) else None
            if not _is_trimmed_nonempty_str(neg_id) or ac is None or ac.get("kind") != "illegal_transition":
                add_error(
                    "FSM_PROHIBITED_UNTESTED",
                    ploc,
                    "Prohibited transition %s -> %s lacks an illegal_transition AC."
                    % (pt.get("from", "?"), pt.get("to", "?")),
                )


def validate_ux_contracts(
    pkg: Dict[str, Any], profile: Optional[Dict[str, Any]], add_error: Any
) -> None:
    """Enforce UX_AGGREGATED_MUTATION_FORBIDDEN and UX_DESIGN_SYSTEM_GAP_UNGATED."""
    cui = pkg.get("contracts_and_ui")
    if not isinstance(cui, dict):
        return
    screens = cui.get("ux_screens")
    if not isinstance(screens, list):
        return

    forbid_agg = (
        profile["forbid_mutating_in_aggregated_view"]
        if isinstance(profile, dict) and isinstance(profile.get("forbid_mutating_in_aggregated_view"), bool)
        else True
    )
    require_agg_ro = (
        profile["require_aggregated_view_readonly_state"]
        if isinstance(profile, dict) and isinstance(profile.get("require_aggregated_view_readonly_state"), bool)
        else False
    )
    require_ds_prop = (
        profile["require_design_system_proposal_on_gap"]
        if isinstance(profile, dict) and isinstance(profile.get("require_design_system_proposal_on_gap"), bool)
        else True
    )

    for idx, scr in enumerate(screens):
        if not isinstance(scr, dict):
            continue
        loc = "$.contracts_and_ui.ux_screens[%d]" % idx
        mstates = scr.get("mandatory_states")
        if require_agg_ro and isinstance(mstates, list) and "aggregated_view_readonly" not in mstates:
            add_error(
                "UX_AGGREGATED_MUTATION_FORBIDDEN",
                "%s.mandatory_states" % loc,
                "Screen '%s' lacks 'aggregated_view_readonly' mandatory state under tenant profile."
                % scr.get("id", "?"),
            )

        actions = scr.get("actions")
        if forbid_agg and isinstance(actions, list):
            for a_idx, act in enumerate(actions):
                if (
                    isinstance(act, dict)
                    and act.get("mutating") is True
                    and act.get("allowed_in_aggregated_view") is True
                ):
                    add_error(
                        "UX_AGGREGATED_MUTATION_FORBIDDEN",
                        "%s.actions[%d].allowed_in_aggregated_view" % (loc, a_idx),
                        "Mutating UI action '%s' cannot set allowed_in_aggregated_view=true."
                        % act.get("id", "?"),
                    )

        ds_gap = scr.get("design_system_gap")
        if require_ds_prop and isinstance(ds_gap, dict):
            if ds_gap.get("has_gap") is True and ds_gap.get("proposal_required") is not True:
                add_error(
                    "UX_DESIGN_SYSTEM_GAP_UNGATED",
                    "%s.design_system_gap" % loc,
                    "Screen '%s' has design_system_gap.has_gap=true without proposal_required=true."
                    % scr.get("id", "?"),
                )


def _collect_symbol_tables(pkg: Dict[str, Any]) -> Dict[str, Any]:
    """Collect declared node maps for cross-reference and traceability checks."""
    req_ids: Set[str] = set()
    rule_ids: Set[str] = set()
    flow_ids: Set[str] = set()
    entity_ids: Set[str] = set()
    entity_names: Set[str] = set()
    inv_ids: Set[str] = set()
    tr_by_id: Dict[str, Dict[str, Any]] = {}
    fsm_states: Set[str] = set()
    op_by_id: Dict[str, Dict[str, Any]] = {}
    ui_ids: Set[str] = set()
    ac_ids: Set[str] = set()
    adr_ids: Set[str] = set()
    pbi_ids: Set[str] = set()
    slice_ids: Set[str] = set()

    for item in pkg.get("requirements") if isinstance(pkg.get("requirements"), list) else []:
        if isinstance(item, dict) and _is_nonempty_str(item.get("id")):
            req_ids.add(item["id"])
    for item in pkg.get("business_rules") if isinstance(pkg.get("business_rules"), list) else []:
        if isinstance(item, dict) and _is_nonempty_str(item.get("id")):
            rule_ids.add(item["id"])
    for item in pkg.get("business_flows") if isinstance(pkg.get("business_flows"), list) else []:
        if isinstance(item, dict) and _is_nonempty_str(item.get("id")):
            flow_ids.add(item["id"])
    for item in pkg.get("pbi_drafts") if isinstance(pkg.get("pbi_drafts"), list) else []:
        if isinstance(item, dict) and _is_nonempty_str(item.get("id")):
            pbi_ids.add(item["id"])

    ddm = pkg.get("domain_data_model")
    if isinstance(ddm, dict) and isinstance(ddm.get("entities"), list):
        for ent in ddm["entities"]:
            if not isinstance(ent, dict):
                continue
            if _is_nonempty_str(ent.get("id")):
                entity_ids.add(ent["id"])
            if _is_trimmed_nonempty_str(ent.get("name")):
                entity_names.add(ent["name"].strip())
            if isinstance(ent.get("invariants"), list):
                for inv in ent["invariants"]:
                    if isinstance(inv, dict) and _is_nonempty_str(inv.get("id")):
                        inv_ids.add(inv["id"])

    if isinstance(pkg.get("state_machines"), list):
        for fsm in pkg["state_machines"]:
            if not isinstance(fsm, dict):
                continue
            if isinstance(fsm.get("states"), list):
                for st in fsm["states"]:
                    if isinstance(st, dict) and _is_nonempty_str(st.get("name")):
                        fsm_states.add(st["name"])
            if isinstance(fsm.get("transitions"), list):
                for tr in fsm["transitions"]:
                    if isinstance(tr, dict) and _is_nonempty_str(tr.get("id")):
                        tr_by_id[tr["id"]] = tr

    cui = pkg.get("contracts_and_ui")
    if isinstance(cui, dict):
        if isinstance(cui.get("api_operations"), list):
            for op in cui["api_operations"]:
                if isinstance(op, dict) and _is_nonempty_str(op.get("id")):
                    op_by_id[op["id"]] = op
        if isinstance(cui.get("ux_screens"), list):
            for scr in cui["ux_screens"]:
                if isinstance(scr, dict) and _is_nonempty_str(scr.get("id")):
                    ui_ids.add(scr["id"])

    for item in pkg.get("acceptance_criteria") if isinstance(pkg.get("acceptance_criteria"), list) else []:
        if isinstance(item, dict) and _is_nonempty_str(item.get("id")):
            ac_ids.add(item["id"])
    for item in pkg.get("adrs") if isinstance(pkg.get("adrs"), list) else []:
        if isinstance(item, dict) and _is_nonempty_str(item.get("id")):
            adr_ids.add(item["id"])
    for item in pkg.get("slices") if isinstance(pkg.get("slices"), list) else []:
        if isinstance(item, dict) and _is_nonempty_str(item.get("id")):
            slice_ids.add(item["id"])

    return {
        "req_ids": req_ids,
        "rule_ids": rule_ids,
        "flow_ids": flow_ids,
        "entity_ids": entity_ids,
        "entity_names": entity_names,
        "inv_ids": inv_ids,
        "tr_by_id": tr_by_id,
        "fsm_states": fsm_states,
        "op_by_id": op_by_id,
        "ui_ids": ui_ids,
        "ac_ids": ac_ids,
        "adr_ids": adr_ids,
        "pbi_ids": pbi_ids,
        "slice_ids": slice_ids,
    }


def _check_ref_list(
    refs: Any, valid_set: Set[str], location: str, label: str, add_error: Any
) -> None:
    """Emit ORPHAN_REFERENCE for any unresolved ID in a list."""
    if not isinstance(refs, list):
        return
    for ref in refs:
        if isinstance(ref, str) and ref not in valid_set:
            add_error(
                "ORPHAN_REFERENCE",
                location,
                "Unresolved %s reference '%s'." % (label, ref),
            )


def validate_cross_refs_and_traceability(pkg: Dict[str, Any], add_error: Any) -> None:
    """Enforce ORPHAN_REFERENCE, CROSS_REF_CONTRADICTION, and TRACEABILITY_GAP."""
    sym = _collect_symbol_tables(pkg)

    # 1. ORPHAN_REFERENCE across all reference sites
    for idx, rule in enumerate(pkg.get("business_rules") if isinstance(pkg.get("business_rules"), list) else []):
        if isinstance(rule, dict):
            _check_ref_list(
                rule.get("req_ids"), sym["req_ids"], "$.business_rules[%d].req_ids" % idx, "REQ", add_error
            )

    for idx, pbi in enumerate(pkg.get("pbi_drafts") if isinstance(pkg.get("pbi_drafts"), list) else []):
        if isinstance(pbi, dict):
            _check_ref_list(pbi.get("flow_ids"), sym["flow_ids"], "$.pbi_drafts[%d].flow_ids" % idx, "FL", add_error)
            _check_ref_list(pbi.get("rule_ids"), sym["rule_ids"], "$.pbi_drafts[%d].rule_ids" % idx, "BR", add_error)
            _check_ref_list(pbi.get("ac_ids"), sym["ac_ids"], "$.pbi_drafts[%d].ac_ids" % idx, "AC", add_error)

    ddm = pkg.get("domain_data_model")
    if isinstance(ddm, dict) and isinstance(ddm.get("context_map"), list):
        for cm_idx, cm in enumerate(ddm["context_map"]):
            if not isinstance(cm, dict):
                continue
            target = cm.get("target_entity")
            if _is_trimmed_nonempty_str(target):
                tval = target.strip()
                if tval not in sym["entity_ids"] and tval not in sym["entity_names"]:
                    add_error(
                        "ORPHAN_REFERENCE",
                        "$.domain_data_model.context_map[%d].target_entity" % cm_idx,
                        "Unresolved ENT reference '%s'." % target,
                    )

    if isinstance(ddm, dict) and isinstance(ddm.get("entities"), list):
        for e_idx, ent in enumerate(ddm["entities"]):
            if isinstance(ent, dict) and isinstance(ent.get("invariants"), list):
                for i_idx, inv in enumerate(ent["invariants"]):
                    if isinstance(inv, dict):
                        rid = inv.get("rule_id", "")
                        if not isinstance(rid, str) or rid not in sym["rule_ids"]:
                            add_error(
                                "ORPHAN_REFERENCE",
                                "$.domain_data_model.entities[%d].invariants[%d].rule_id" % (e_idx, i_idx),
                                "Unresolved BR reference '%s'." % rid,
                            )

    for idx, fsm in enumerate(pkg.get("state_machines") if isinstance(pkg.get("state_machines"), list) else []):
        if not isinstance(fsm, dict):
            continue
        eid = fsm.get("entity_id", "")
        if isinstance(eid, str) and eid not in sym["entity_ids"]:
            add_error(
                "ORPHAN_REFERENCE",
                "$.state_machines[%d].entity_id" % idx,
                "Unresolved ENT reference '%s'." % eid,
            )
        for t_idx, tr in enumerate(fsm.get("transitions") if isinstance(fsm.get("transitions"), list) else []):
            if isinstance(tr, dict):
                _check_ref_list(
                    tr.get("rule_ids"),
                    sym["rule_ids"],
                    "$.state_machines[%d].transitions[%d].rule_ids" % (idx, t_idx),
                    "BR",
                    add_error,
                )
        for p_idx, pt in enumerate(
            fsm.get("prohibited_transitions") if isinstance(fsm.get("prohibited_transitions"), list) else []
        ):
            if isinstance(pt, dict):
                neg_id = pt.get("negative_ac_id", "")
                if _is_trimmed_nonempty_str(neg_id) and neg_id not in sym["ac_ids"]:
                    add_error(
                        "ORPHAN_REFERENCE",
                        "$.state_machines[%d].prohibited_transitions[%d].negative_ac_id" % (idx, p_idx),
                        "Unresolved AC reference '%s'." % neg_id,
                    )

    for idx, dt in enumerate(pkg.get("decision_tables") if isinstance(pkg.get("decision_tables"), list) else []):
        if isinstance(dt, dict):
            rid = dt.get("rule_id", "")
            if not isinstance(rid, str) or rid not in sym["rule_ids"]:
                add_error(
                    "ORPHAN_REFERENCE",
                    "$.decision_tables[%d].rule_id" % idx,
                    "Unresolved BR reference '%s'." % rid,
                )

    cui = pkg.get("contracts_and_ui")
    if isinstance(cui, dict):
        ops = cui.get("api_operations") if isinstance(cui.get("api_operations"), list) else []
        for idx, op in enumerate(ops):
            if not isinstance(op, dict):
                continue
            loc = "$.contracts_and_ui.api_operations[%d]" % idx
            _check_ref_list(op.get("req_ids"), sym["req_ids"], "%s.req_ids" % loc, "REQ", add_error)
            _check_ref_list(op.get("rule_ids"), sym["rule_ids"], "%s.rule_ids" % loc, "BR", add_error)
            _check_ref_list(
                op.get("fsm_transition_ids"), set(sym["tr_by_id"].keys()), "%s.fsm_transition_ids" % loc, "TR", add_error
            )

            # 2. CROSS_REF_CONTRADICTION on operations vs transitions
            tr_ids = op.get("fsm_transition_ids") if isinstance(op.get("fsm_transition_ids"), list) else []
            if op.get("mutating") is False and len(tr_ids) > 0:
                add_error(
                    "CROSS_REF_CONTRADICTION",
                    loc,
                    "Non-mutating operation '%s' cannot bind FSM transitions (%s)."
                    % (op.get("id", "?"), ", ".join(str(x) for x in tr_ids)),
                )
            if op.get("method") == "GET" and op.get("mutating") is True:
                add_error(
                    "CROSS_REF_CONTRADICTION",
                    loc,
                    "GET operation '%s' cannot declare mutating=true." % op.get("id", "?"),
                )
            tr_rule_set: Set[str] = set()
            for tid in tr_ids:
                tr = sym["tr_by_id"].get(tid)
                if tr and isinstance(tr.get("rule_ids"), list):
                    tr_rule_set.update(r for r in tr["rule_ids"] if isinstance(r, str))
            if tr_rule_set and isinstance(op.get("rule_ids"), list):
                op_rule_set = {r for r in op["rule_ids"] if isinstance(r, str)}
                if op_rule_set != tr_rule_set:
                    add_error(
                        "CROSS_REF_CONTRADICTION",
                        "%s.rule_ids" % loc,
                        "Operation '%s' rule_ids %s contradict linked FSM transition rule_ids %s."
                        % (op.get("id", "?"), sorted(op_rule_set), sorted(tr_rule_set)),
                    )

        evts = cui.get("event_contracts") if isinstance(cui.get("event_contracts"), list) else []
        for idx, evt in enumerate(evts):
            if isinstance(evt, dict):
                peid = evt.get("producer_entity_id", "")
                if not isinstance(peid, str) or peid not in sym["entity_ids"]:
                    add_error(
                        "ORPHAN_REFERENCE",
                        "$.contracts_and_ui.event_contracts[%d].producer_entity_id" % idx,
                        "Unresolved ENT reference '%s'." % peid,
                    )

        screens = cui.get("ux_screens") if isinstance(cui.get("ux_screens"), list) else []
        for idx, scr in enumerate(screens):
            if not isinstance(scr, dict):
                continue
            for a_idx, act in enumerate(scr.get("actions") if isinstance(scr.get("actions"), list) else []):
                if not isinstance(act, dict):
                    continue
                aloc = "$.contracts_and_ui.ux_screens[%d].actions[%d]" % (idx, a_idx)
                oid = act.get("operation_id", "")
                if not isinstance(oid, str) or oid not in sym["op_by_id"]:
                    add_error(
                        "ORPHAN_REFERENCE",
                        "%s.operation_id" % aloc,
                        "Unresolved OP reference '%s'." % oid,
                    )
                else:
                    linked_op = sym["op_by_id"][oid]
                    if (
                        isinstance(act.get("mutating"), bool)
                        and isinstance(linked_op.get("mutating"), bool)
                        and act["mutating"] != linked_op["mutating"]
                    ):
                        add_error(
                            "CROSS_REF_CONTRADICTION",
                            aloc,
                            "UI action '%s' mutating=%s contradicts operation '%s' mutating=%s."
                            % (act.get("id", "?"), act["mutating"], oid, linked_op["mutating"]),
                        )
                    act_perm = act.get("permission", "")
                    op_perm = linked_op.get("permission", "")
                    if (
                        _is_trimmed_nonempty_str(act_perm)
                        and _is_trimmed_nonempty_str(op_perm)
                        and act_perm != op_perm
                    ):
                        add_error(
                            "CROSS_REF_CONTRADICTION",
                            "%s.permission" % aloc,
                            "UI action '%s' permission '%s' contradicts operation '%s' permission '%s'."
                            % (act.get("id", "?"), act_perm, oid, op_perm),
                        )
                allowed_states = act.get("allowed_fsm_states")
                if sym["fsm_states"] and isinstance(allowed_states, list):
                    for sname in allowed_states:
                        if isinstance(sname, str) and sname not in sym["fsm_states"]:
                            add_error(
                                "CROSS_REF_CONTRADICTION",
                                "%s.allowed_fsm_states" % aloc,
                                "UI action '%s' references unknown FSM state '%s'."
                                % (act.get("id", "?"), sname),
                            )

    for idx, ac in enumerate(pkg.get("acceptance_criteria") if isinstance(pkg.get("acceptance_criteria"), list) else []):
        if isinstance(ac, dict):
            _check_ref_list(ac.get("req_ids"), sym["req_ids"], "$.acceptance_criteria[%d].req_ids" % idx, "REQ", add_error)
            _check_ref_list(ac.get("rule_ids"), sym["rule_ids"], "$.acceptance_criteria[%d].rule_ids" % idx, "BR", add_error)

    for idx, sl in enumerate(pkg.get("slices") if isinstance(pkg.get("slices"), list) else []):
        if not isinstance(sl, dict):
            continue
        sloc = "$.slices[%d]" % idx
        _check_ref_list(sl.get("depends_on"), sym["slice_ids"], "%s.depends_on" % sloc, "SL", add_error)
        pbi_id = sl.get("pbi_id", "")
        if not isinstance(pbi_id, str) or pbi_id not in sym["pbi_ids"]:
            add_error("ORPHAN_REFERENCE", "%s.pbi_id" % sloc, "Unresolved PBI reference '%s'." % pbi_id)
        _check_ref_list(sl.get("req_ids"), sym["req_ids"], "%s.req_ids" % sloc, "REQ", add_error)
        _check_ref_list(sl.get("entity_ids"), sym["entity_ids"], "%s.entity_ids" % sloc, "ENT", add_error)
        _check_ref_list(
            sl.get("operation_ids"), set(sym["op_by_id"].keys()), "%s.operation_ids" % sloc, "OP", add_error
        )
        _check_ref_list(sl.get("screen_ids"), sym["ui_ids"], "%s.screen_ids" % sloc, "UI", add_error)
        _check_ref_list(sl.get("ac_ids"), sym["ac_ids"], "%s.ac_ids" % sloc, "AC", add_error)
        if "adr_ids" in sl:
            _check_ref_list(sl.get("adr_ids"), sym["adr_ids"], "%s.adr_ids" % sloc, "ADR", add_error)

    all_known_ids = (
        sym["req_ids"]
        | sym["rule_ids"]
        | sym["inv_ids"]
        | sym["adr_ids"]
        | sym["entity_ids"]
        | sym["flow_ids"]
        | set(sym["op_by_id"].keys())
        | sym["ui_ids"]
        | sym["ac_ids"]
        | sym["slice_ids"]
        | sym["pbi_ids"]
    )
    for idx, ct in enumerate(pkg.get("closure_targets") if isinstance(pkg.get("closure_targets"), list) else []):
        if isinstance(ct, dict):
            src_id = ct.get("source_id", "")
            if _is_nonempty_str(src_id) and src_id not in all_known_ids:
                add_error(
                    "ORPHAN_REFERENCE",
                    "$.closure_targets[%d].source_id" % idx,
                    "Unresolved closure target source_id '%s'." % src_id,
                )

    # 3. TRACEABILITY_GAP: every REQ-* and BR-* covered in OP/INV and AC
    op_reqs: Set[str] = set()
    op_rules: Set[str] = set()
    for op in sym["op_by_id"].values():
        if isinstance(op.get("req_ids"), list):
            op_reqs.update(r for r in op["req_ids"] if isinstance(r, str))
        if isinstance(op.get("rule_ids"), list):
            op_rules.update(r for r in op["rule_ids"] if isinstance(r, str))

    inv_rules: Set[str] = set()
    if isinstance(ddm, dict) and isinstance(ddm.get("entities"), list):
        for ent in ddm["entities"]:
            if isinstance(ent, dict) and isinstance(ent.get("invariants"), list):
                for inv in ent["invariants"]:
                    if isinstance(inv, dict) and _is_nonempty_str(inv.get("rule_id")):
                        inv_rules.add(inv["rule_id"])

    inv_reqs: Set[str] = set()
    for rule in pkg.get("business_rules") if isinstance(pkg.get("business_rules"), list) else []:
        if isinstance(rule, dict) and rule.get("id") in inv_rules and isinstance(rule.get("req_ids"), list):
            inv_reqs.update(r for r in rule["req_ids"] if isinstance(r, str))

    ac_reqs: Set[str] = set()
    ac_rules: Set[str] = set()
    for ac in pkg.get("acceptance_criteria") if isinstance(pkg.get("acceptance_criteria"), list) else []:
        if isinstance(ac, dict):
            if isinstance(ac.get("req_ids"), list):
                ac_reqs.update(r for r in ac["req_ids"] if isinstance(r, str))
            if isinstance(ac.get("rule_ids"), list):
                ac_rules.update(r for r in ac["rule_ids"] if isinstance(r, str))

    for idx, req in enumerate(pkg.get("requirements") if isinstance(pkg.get("requirements"), list) else []):
        if not isinstance(req, dict) or not _is_nonempty_str(req.get("id")):
            continue
        rid = req["id"]
        if rid not in (op_reqs | inv_reqs) or rid not in ac_reqs:
            add_error(
                "TRACEABILITY_GAP",
                "$.requirements[%d]" % idx,
                "Requirement '%s' lacks downstream OP/INV or AC coverage." % rid,
            )

    for idx, rule in enumerate(pkg.get("business_rules") if isinstance(pkg.get("business_rules"), list) else []):
        if not isinstance(rule, dict) or not _is_nonempty_str(rule.get("id")):
            continue
        bid = rule["id"]
        if bid not in (op_rules | inv_rules) or bid not in ac_rules:
            add_error(
                "TRACEABILITY_GAP",
                "$.business_rules[%d]" % idx,
                "Business rule '%s' lacks downstream OP/INV or AC coverage." % bid,
            )


def validate_slice_dag(pkg: Dict[str, Any], add_error: Any) -> None:
    """Enforce SLICE_CYCLE over slices[].depends_on."""
    slices = pkg.get("slices")
    if not isinstance(slices, list):
        return
    graph: Dict[str, List[str]] = {}
    for sl in slices:
        if isinstance(sl, dict) and _is_nonempty_str(sl.get("id")):
            deps = sl.get("depends_on") if isinstance(sl.get("depends_on"), list) else []
            graph[sl["id"]] = [d for d in deps if isinstance(d, str)]

    state: Dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=visited
    reported: Set[Tuple[str, ...]] = set()

    def _dfs(node: str, path: List[str]) -> None:
        state[node] = 1
        for dep in graph.get(node, []):
            if dep not in graph:
                continue
            dep_state = state.get(dep, 0)
            if dep_state == 1:
                cycle = tuple(path[path.index(dep):] + [dep]) if dep in path else (node, dep)
                if cycle not in reported:
                    reported.add(cycle)
                    add_error(
                        "SLICE_CYCLE",
                        "$.slices",
                        "Cycle detected in slice dependencies: %s." % " -> ".join(cycle),
                    )
            elif dep_state == 0:
                _dfs(dep, path + [dep])
        state[node] = 2

    for sid in sorted(graph.keys()):
        if state.get(sid, 0) == 0:
            _dfs(sid, [sid])


def _matches_entity_token(blob: str, token: Any) -> bool:
    """Return True when token appears in blob with identifier word boundaries."""
    if not _is_trimmed_nonempty_str(token):
        return False
    pattern = r"(?<![A-Za-z0-9_-])%s(?![A-Za-z0-9_-])" % re.escape(token.strip())
    return re.search(pattern, blob) is not None


def validate_profile_rules(
    pkg: Dict[str, Any], profile: Dict[str, Any], add_error: Any
) -> None:
    """Validate profile schema and enforce PROFILE_VIOLATION rules."""
    if not isinstance(profile, dict):
        add_error("PROFILE_VIOLATION", "profile", "Profile must be a JSON object.")
        return

    str_keys = ("profile_id", "version", "description")
    bool_keys = (
        "require_tenant_aware_aggregate_roots",
        "forbid_mutating_in_aggregated_view",
        "require_aggregated_view_readonly_state",
        "require_permission_on_mutations",
        "require_design_system_proposal_on_gap",
    )
    str_list_keys = ("forbidden_local_route_prefixes", "pbi_forbidden_patterns")

    profile_schema_ok = True
    for key in REQUIRED_PROFILE_KEYS:
        if key not in profile:
            add_error(
                "PROFILE_VIOLATION",
                "profile",
                "Profile missing required field '%s'." % key,
            )
            profile_schema_ok = False
            continue
        val = profile[key]
        if key in str_keys:
            if not _is_trimmed_nonempty_str(val):
                add_error(
                    "PROFILE_VIOLATION",
                    "profile.%s" % key,
                    "Profile field '%s' must be a non-empty string." % key,
                )
                profile_schema_ok = False
        elif key in bool_keys:
            if not isinstance(val, bool):
                add_error(
                    "PROFILE_VIOLATION",
                    "profile.%s" % key,
                    "Profile field '%s' must be a boolean." % key,
                )
                profile_schema_ok = False
        elif key in str_list_keys:
            if not _is_str_list(val):
                add_error(
                    "PROFILE_VIOLATION",
                    "profile.%s" % key,
                    "Profile field '%s' must be an array of strings." % key,
                )
                profile_schema_ok = False
    if "pbi_prose_forbidden_patterns" in profile:
        raw_prose = profile.get("pbi_prose_forbidden_patterns")
        if not _is_str_list(raw_prose):
            add_error(
                "PROFILE_VIOLATION",
                "profile.pbi_prose_forbidden_patterns",
                "Profile field 'pbi_prose_forbidden_patterns' must be an array of strings.",
            )
        else:
            for pat in raw_prose:
                try:
                    re.compile(pat)
                except re.error as exc:
                    add_error(
                        "PROFILE_VIOLATION",
                        "profile.pbi_prose_forbidden_patterns",
                        "Invalid regex '%s': %s" % (pat, exc),
                    )
    if not profile_schema_ok:
        return

    adrs = pkg.get("adrs") if isinstance(pkg.get("adrs"), list) else []
    ddm = pkg.get("domain_data_model")
    if profile["require_tenant_aware_aggregate_roots"] and isinstance(ddm, dict):
        entities = ddm.get("entities") if isinstance(ddm.get("entities"), list) else []
        for idx, ent in enumerate(entities):
            if not isinstance(ent, dict):
                continue
            eloc = "$.domain_data_model.entities[%d]" % idx
            role = ent.get("role")
            policy = ent.get("tenant_policy")
            if role == "AggregateRoot" and policy != "TenantAwareEntity":
                exempted = False
                if policy == "GlobalCatalog":
                    ename = ent.get("name", "")
                    eid = ent.get("id", "")
                    for adr in adrs:
                        if not isinstance(adr, dict):
                            continue
                        if adr.get("status") == "superseded":
                            continue
                        blob = " ".join(
                            str(adr.get(k, "")) for k in ("title", "context", "decision")
                        )
                        if not re.search(r"\bGlobalCatalog\b", blob):
                            continue
                        if _matches_entity_token(blob, eid) or _matches_entity_token(blob, ename):
                            exempted = True
                            break
                if not exempted:
                    add_error(
                        "PROFILE_VIOLATION",
                        "%s.tenant_policy" % eloc,
                        "AggregateRoot '%s' requires tenant_policy 'TenantAwareEntity' (got '%s')."
                        % (ent.get("id", "?"), policy),
                    )
            elif role == "InternalEntity" and policy != "InheritedFromRoot":
                add_error(
                    "PROFILE_VIOLATION",
                    "%s.tenant_policy" % eloc,
                    "InternalEntity '%s' requires tenant_policy 'InheritedFromRoot' (got '%s')."
                    % (ent.get("id", "?"), policy),
                )

    cui = pkg.get("contracts_and_ui")
    if isinstance(cui, dict):
        req_perm = profile["require_permission_on_mutations"]
        forbidden_prefixes = profile["forbidden_local_route_prefixes"]

        ops = cui.get("api_operations") if isinstance(cui.get("api_operations"), list) else []
        for idx, op in enumerate(ops):
            if not isinstance(op, dict):
                continue
            loc = "$.contracts_and_ui.api_operations[%d]" % idx
            if req_perm and op.get("mutating") is True and not _is_trimmed_nonempty_str(op.get("permission")):
                add_error(
                    "PROFILE_VIOLATION",
                    "%s.permission" % loc,
                    "Mutating operation '%s' requires non-empty permission." % op.get("id", "?"),
                )
            route = op.get("route", "")
            if isinstance(route, str):
                for prefix in forbidden_prefixes:
                    if isinstance(prefix, str) and prefix and (route.startswith(prefix) or prefix in route):
                        add_error(
                            "PROFILE_VIOLATION",
                            "%s.route" % loc,
                            "Route '%s' uses forbidden local prefix '%s'." % (route, prefix),
                        )

        screens = cui.get("ux_screens") if isinstance(cui.get("ux_screens"), list) else []
        for idx, scr in enumerate(screens):
            if not isinstance(scr, dict):
                continue
            loc = "$.contracts_and_ui.ux_screens[%d]" % idx
            route = scr.get("route", "")
            if isinstance(route, str):
                for prefix in forbidden_prefixes:
                    if isinstance(prefix, str) and prefix and (route.startswith(prefix) or prefix in route):
                        add_error(
                            "PROFILE_VIOLATION",
                            "%s.route" % loc,
                            "Screen route '%s' uses forbidden local prefix '%s'." % (route, prefix),
                        )
            actions = scr.get("actions") if isinstance(scr.get("actions"), list) else []
            for a_idx, act in enumerate(actions):
                if (
                    req_perm
                    and isinstance(act, dict)
                    and act.get("mutating") is True
                    and not _is_trimmed_nonempty_str(act.get("permission"))
                ):
                    add_error(
                        "PROFILE_VIOLATION",
                        "%s.actions[%d].permission" % (loc, a_idx),
                        "Mutating UI action '%s' requires non-empty permission." % act.get("id", "?"),
                    )


def validate_package_data(
    pkg: Any,
    package_sha256: str,
    profile: Optional[Dict[str, Any]] = None,
    profile_sha256: Optional[str] = None,
    profile_name: str = "none",
) -> Dict[str, Any]:
    """Validate an already-parsed JSON package and return an aidor-report dict."""
    errors: List[Dict[str, str]] = []
    warnings: List[Dict[str, str]] = []
    checks_run: List[str] = []

    def add_error(code: str, location: str, message: str) -> None:
        errors.append(_finding(code, location, message))

    def add_warning(code: str, location: str, message: str) -> None:
        warnings.append(_finding(code, location, message))

    if not isinstance(pkg, dict):
        add_error("SCHEMA_INVALID", "$", "Design package root must be a JSON object.")
        return {
            "passed": False,
            "package_id": "UNKNOWN",
            "package_sha256": package_sha256,
            "work_class": "UNKNOWN",
            "profile": profile_name,
            "profile_sha256": profile_sha256,
            "checks_run": ["schema"],
            "errors": errors,
            "warnings": warnings,
        }

    pkg_id = pkg.get("package_id") if isinstance(pkg.get("package_id"), str) else "UNKNOWN"
    work_class = pkg.get("work_class") if isinstance(pkg.get("work_class"), str) else "UNKNOWN"
    resolved_profile = (
        profile["profile_id"]
        if isinstance(profile, dict) and isinstance(profile.get("profile_id"), str)
        else (pkg.get("profile") if isinstance(pkg.get("profile"), str) else profile_name)
    )

    checks_run.append("schema")
    validate_schema(pkg, add_error)

    checks_run.append("odd_discovery")
    validate_odd_and_discovery(pkg, add_error, add_warning)

    checks_run.append("pbi_tech_leak")
    validate_pbi_tech_leak(
        pkg, profile, add_error, report_profile_errors=(profile is None)
    )

    checks_run.append("domain_ownership")
    validate_domain_ownership(pkg, add_error)

    checks_run.append("state_machines")
    validate_state_machines(pkg, add_error)

    checks_run.append("ux_contracts")
    validate_ux_contracts(pkg, profile, add_error)

    checks_run.append("cross_refs_and_traceability")
    validate_cross_refs_and_traceability(pkg, add_error)

    checks_run.append("slice_dag")
    validate_slice_dag(pkg, add_error)

    if profile is not None:
        checks_run.append("profile")
        validate_profile_rules(pkg, profile, add_error)

    return {
        "passed": len(errors) == 0,
        "package_id": _ascii(pkg_id),
        "package_sha256": package_sha256,
        "work_class": _ascii(work_class),
        "profile": _ascii(resolved_profile),
        "profile_sha256": profile_sha256,
        "checks_run": checks_run,
        "errors": errors,
        "warnings": warnings,
    }


def _render_text_report(report: Dict[str, Any]) -> str:
    """Format an ASCII human-readable summary of the validation report."""
    lines = [
        "AI-DOR DESIGN PACKAGE VALIDATOR",
        "=" * 70,
        "Package: %s   Class: %s   Profile: %s"
        % (report["package_id"], report["work_class"], report["profile"]),
        "Package SHA-256: %s" % report["package_sha256"],
        "Profile SHA-256: %s" % (report["profile_sha256"] or "none"),
        "Checks: %s" % ", ".join(report["checks_run"]),
    ]
    if report["errors"]:
        lines.append("-" * 70)
        for err in report["errors"]:
            lines.append("[ERROR] %s @ %s: %s" % (err["code"], err["location"], err["message"]))
    if report["warnings"]:
        lines.append("-" * 70)
        for warn in report["warnings"]:
            lines.append("[WARN]  %s @ %s: %s" % (warn["code"], warn["location"], warn["message"]))
    lines.append("=" * 70)
    lines.append(
        "Errors: %d   Warnings: %d   RESULT: %s"
        % (len(report["errors"]), len(report["warnings"]), "PASS" if report["passed"] else "FAIL")
    )
    return "\n".join(lines) + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic AI-DoR validator for upstream-agentic-standard Design Packages."
    )
    parser.add_argument("package_path", help="Path to the Design Package JSON file.")
    parser.add_argument(
        "--profile",
        dest="profile_path",
        default=None,
        help="Optional path to a domain profile JSON file.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Run strict AI-DoR gate verification and exit non-zero on failure.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit aidor-report.schema.json output to stdout.",
    )
    args = parser.parse_args(argv)

    if not os.path.isfile(args.package_path):
        sys.stderr.write("error: package file not found: %s\n" % _ascii(args.package_path))
        return 2

    raw_pkg, pkg_sha256 = _sha256_file(args.package_path)
    profile_data: Optional[Dict[str, Any]] = None
    profile_sha256: Optional[str] = None
    profile_label = "none"

    if args.profile_path is not None:
        if not os.path.isfile(args.profile_path):
            sys.stderr.write("error: profile file not found: %s\n" % _ascii(args.profile_path))
            return 2
        raw_profile, profile_sha256 = _sha256_file(args.profile_path)
        profile_label = os.path.basename(args.profile_path)
        try:
            parsed_profile = json.loads(raw_profile.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            report = {
                "passed": False,
                "package_id": "UNKNOWN",
                "package_sha256": pkg_sha256,
                "work_class": "UNKNOWN",
                "profile": _ascii(profile_label),
                "profile_sha256": profile_sha256,
                "checks_run": ["profile"],
                "errors": [_finding("PROFILE_VIOLATION", "profile", "Invalid profile JSON: %s" % exc)],
                "warnings": [],
            }
            out = json.dumps(report, indent=2) + "\n" if args.json else _render_text_report(report)
            sys.stdout.write(out)
            return 1
        if not isinstance(parsed_profile, dict):
            profile_data = {}
        else:
            profile_data = parsed_profile

    try:
        pkg_data = json.loads(raw_pkg.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        report = {
            "passed": False,
            "package_id": "UNKNOWN",
            "package_sha256": pkg_sha256,
            "work_class": "UNKNOWN",
            "profile": _ascii(
                profile_data.get("profile_id", profile_label)
                if isinstance(profile_data, dict)
                else profile_label
            ),
            "profile_sha256": profile_sha256,
            "checks_run": ["schema"],
            "errors": [_finding("SCHEMA_INVALID", "$", "Invalid JSON: %s" % exc)],
            "warnings": [],
        }
        out = json.dumps(report, indent=2) + "\n" if args.json else _render_text_report(report)
        sys.stdout.write(out)
        return 1

    report = validate_package_data(
        pkg_data,
        package_sha256=pkg_sha256,
        profile=profile_data,
        profile_sha256=profile_sha256,
        profile_name=profile_label,
    )

    if args.json:
        sys.stdout.write(json.dumps(report, indent=2) + "\n")
    else:
        sys.stdout.write(_render_text_report(report))

    if report["passed"]:
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
