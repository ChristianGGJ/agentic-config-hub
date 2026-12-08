#!/usr/bin/env python3
"""Offline Pre-Dev friction benchmark, sibling to scripts/friction_bench.py.

Measures pre-development friction per recorded engagement directory without
collapsing metrics into a composite score. Unobserved metrics report explicit
"n/a" along with source/reason metadata rather than guessing zeroes.

Tracked dimensions:
  owner_questions              count from design packages, specs, manifests,
                               and elicitation logs
  gate_review_rounds           audit verdict rounds and manifest gate approvals
  blocking_open_questions      blocking hot spots with status != RESOLVED in
                               design packages
  class_escalation_rate        ratio of work items escalated upward (S->M->L)
  aidor_first_pass_rate        ratio of passed rounds across AI-DoR reports
  spike_count                  exploratory spike records observed
  spike_disposal_rate          ratio of throwaway_code_spike with code_discarded
  post_handoff_design_defects  escaped design defects in handoff/audits/exec
  scope_deviations             deviations from audit envelopes or handoff

Optionally links a friction_bench.py JSON report via --execution-report to emit
side-by-side execution_comparison keyed by engagement_id.
"""
import argparse
import glob
import json
import os
import re
import sys

NA = "n/a"

METRIC_KEYS = (
    "owner_questions",
    "gate_review_rounds",
    "blocking_open_questions",
    "class_escalation_rate",
    "aidor_first_pass_rate",
    "spike_count",
    "spike_disposal_rate",
    "post_handoff_design_defects",
    "scope_deviations",
)

CLASS_ORDER = {"S": 0, "M": 1, "L": 2, "IRREVERSIBLE": 3}

SECTION0_RE = re.compile(r"^##\s+(?:0[a-z]\b|0\.\s+(?:Original\s+request|Owner))", re.M | re.I)
ANY_H2_RE = re.compile(r"^##\s+", re.M)
Q_ID_RE = re.compile(r"\bQ-(?:[A-Z0-9]+-)*\d+\b")
GRILL_Q_RE = re.compile(r"\bgrill-me[`\s]*Q(\d+)\b")
Q_HEADING_RE = re.compile(r"^#{2,4}\s+.*\bQuestions\b", re.I)
TOP_LIST_ITEM_RE = re.compile(r"^(?:\d+\.|[-*])\s+(.+)")
LIST_ITEM_RE = re.compile(r"^\s*(?:\d+\.|[-*])\s+(.+)")

GATE_ROW_RE = re.compile(
    r"^\|\s*Gate\s+([A-Za-z0-9_-]+)\s*\|\s*(.+?)\s*\|", re.M
)
GATE_DONE_WORD_RE = re.compile(
    r"\b(APPROVED|CLOSED_APPROVED|REJECTED|DENIED|CHANGES_REQUESTED|PASSED|FAILED)\b",
    re.I,
)
STATE_GATE_RE = re.compile(
    r"^\|\s*State\s*\|\s*(.+?)\s*\|", re.M
)
STATE_APPROVED_RE = re.compile(
    r"\b(Final\s+Gate|Gate\s+[A-Za-z0-9_-]+)\s+(approved|rejected|denied|passed|failed)\b",
    re.I,
)
GATE_LINE_RE = re.compile(
    r"^\s*(?:[-*]|\d+\.)?\s*Gate\s+([A-Za-z0-9_-]+)"
    r"(?:\s*\((?:round|r)\s*(\d+)\))?\s*:\s*"
    r"(APPROVED|REJECTED|DENIED|CHANGES_REQUESTED|PASSED|FAILED)\b",
    re.M | re.I,
)

CLASS_ROW_RE = re.compile(
    r"^\|\s*Work class\s*\|\s*[*`]*(S|M|L|IRREVERSIBLE)\b", re.M
)
ITEM_ID_RE = re.compile(r"\b([A-Z]{2,}-[A-Z]{2,}-\d+)\b")
ESCALATION_LINE_RE = re.compile(
    r"\b(?:escalat(?:ed|ion)|reclassif(?:ied|ication)|work\s+class)\b"
    r"[^.\n]*?(?<![->])\b(S|M|L)\s*(?:->|to)\s*(M|L|IRREVERSIBLE)\b(?!\s*->)",
    re.I,
)
WORK_CLASS_TRANSITION_RE = re.compile(
    r"^\|\s*Work class\s*\|\s*[*`]*(S|M|L)\s*(?:->|to)\s*(M|L|IRREVERSIBLE)\b",
    re.M | re.I,
)

ENVELOPE_BLOCK_RE = re.compile(r"```json\s*(\{.*?\})\s*```", re.S)
DEFECT_COUNT_RE = re.compile(
    r"(?:post[- ]handoff|escaped)\s+design\s+defects?\s*[:|]\s*[*`]*(\d+)\b",
    re.I,
)
DEFECT_SECTION_RE = re.compile(
    r"^#{2,4}\s+.*(?:Post[- ]Handoff|Escaped).*Design\s+Defects?\b", re.I
)
DEFECT_TAG_RE = re.compile(
    r"\b(?:POST_HANDOFF_DESIGN_DEFECT|ESCAPED_DESIGN_DEFECT)\b"
)
DEV_COUNT_AFTER_RE = re.compile(
    r"scope\s+deviations?\s*[:|]\s*[*`]*(\d+)\b", re.I
)
DEV_COUNT_BEFORE_RE = re.compile(
    r"[*`]*\b(\d+)[*`]*\s+scope\s+deviations?\b", re.I
)
DEV_SECTION_RE = re.compile(r"^#{2,4}\s+.*\bDeviations\b", re.I)


def read_text(path, skipped):
    try:
        with open(path, "r", encoding="utf-8", errors="strict") as fh:
            return fh.read()
    except (OSError, IOError) as exc:
        skipped.append({"path": path, "reason": "unreadable: %s" % exc.__class__.__name__})
        return None
    except ValueError:
        skipped.append({"path": path, "reason": "undecodable bytes (not UTF-8)"})
        return None


def sorted_glob(folder, pattern):
    if not os.path.isdir(folder):
        return []
    return sorted(p for p in glob.glob(os.path.join(folder, pattern)) if os.path.isfile(p))


def strip_section0(text):
    """Remove Section 0 / 0a verbatim quote blocks so quotes are not misread."""
    lines = text.splitlines()
    out = []
    in_s0 = False
    for line in lines:
        if SECTION0_RE.match(line):
            in_s0 = True
            continue
        if in_s0 and ANY_H2_RE.match(line):
            in_s0 = False
        if not in_s0:
            out.append(line)
    return "\n".join(out)


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _extract_aidor_reports(obj):
    """Return list of AI-DoR report dicts from parsed JSON content."""
    if isinstance(obj, dict):
        if isinstance(obj.get("passed"), bool) and "package_id" in obj:
            return [obj]
        for key in ("reports", "rounds"):
            seq = obj.get(key)
            if isinstance(seq, list):
                return [
                    item for item in seq
                    if isinstance(item, dict) and isinstance(item.get("passed"), bool)
                ]
    elif isinstance(obj, list):
        return [
            item for item in obj
            if isinstance(item, dict) and isinstance(item.get("passed"), bool)
        ]
    return []


def _parse_json_or_jsonl(path, skipped):
    text = read_text(path, skipped)
    if text is None:
        return []
    stripped = text.strip()
    if not stripped:
        return []
    try:
        return [json.loads(stripped)]
    except ValueError:
        pass
    items = []
    for lineno, line in enumerate(text.splitlines(), 1):
        part = line.strip()
        if not part:
            continue
        try:
            items.append(json.loads(part))
        except ValueError:
            skipped.append({"path": path, "reason": "broken JSON on line %d" % lineno})
    return items


def collect_json_artifacts(eng_dir, design_reports, skipped):
    """Discover design packages, spikes, AI-DoR reports, and elicitation logs."""
    design_packages = []
    standalone_spikes = []
    aidor_reports = []
    elicitation_questions = []
    elicitation_files = []
    seen_json_paths = set()
    design_sources = []
    spike_sources = []
    aidor_sources = []

    def handle_json_file(path, explicit=False):
        abs_p = os.path.abspath(path)
        if abs_p in seen_json_paths:
            return
        seen_json_paths.add(abs_p)
        text = read_text(path, skipped)
        if text is None:
            return
        try:
            obj = json.loads(text)
        except ValueError:
            skipped.append({"path": path, "reason": "broken JSON"})
            return
        if explicit:
            found = _extract_aidor_reports(obj)
            if found:
                aidor_reports.extend(found)
                aidor_sources.append(path)
            else:
                skipped.append({"path": path, "reason": "unrecognized design report shape"})
            return
        if not isinstance(obj, dict):
            return
        if "package_id" in obj and (
            "hot_spots" in obj or "requirements" in obj or "spikes" in obj
            or "original_request" in obj
        ):
            design_packages.append(obj)
            design_sources.append(path)
        elif "exp_id" in obj and "mode" in obj and "code_discarded" in obj:
            standalone_spikes.append(obj)
            spike_sources.append(path)
        elif isinstance(obj.get("passed"), bool) and "package_id" in obj and (
            "errors" in obj or "checks_run" in obj
        ):
            aidor_reports.append(obj)
            aidor_sources.append(path)

    for path in sorted_glob(eng_dir, "*.json"):
        base = os.path.basename(path)
        if base.endswith("-obs.json") or base.endswith("-snap.json"):
            continue
        handle_json_file(path)

    for sub in ("design", "spikes", "aidor"):
        subdir = os.path.join(eng_dir, sub)
        if not os.path.isdir(subdir):
            continue
        for root, dirs, names in os.walk(subdir):
            dirs[:] = sorted(d for d in dirs if not d.startswith((".", "__", "baseline")))
            for name in sorted(names):
                full = os.path.join(root, name)
                if name.endswith(".json"):
                    handle_json_file(full)
                elif name.endswith(".jsonl") and sub == "design":
                    elicitation_files.append(full)

    for path in sorted_glob(eng_dir, "*.jsonl"):
        elicitation_files.append(path)
    elicitation_files.extend(sorted_glob(os.path.join(eng_dir, "elicitation"), "*.jsonl"))
    elicitation_files = sorted(set(elicitation_files))

    for path in elicitation_files:
        for obj in _parse_json_or_jsonl(path, skipped):
            if isinstance(obj, dict) and isinstance(obj.get("question"), str) and obj["question"].strip():
                elicitation_questions.append(obj)

    for path in design_reports:
        abs_p = os.path.abspath(path)
        if abs_p in seen_json_paths:
            continue
        seen_json_paths.add(abs_p)
        objs = _parse_json_or_jsonl(path, skipped)
        added = False
        for obj in objs:
            found = _extract_aidor_reports(obj)
            if found:
                aidor_reports.extend(found)
                added = True
        if added:
            aidor_sources.append(path)

    return {
        "design_packages": design_packages,
        "design_sources": design_sources,
        "standalone_spikes": standalone_spikes,
        "spike_sources": spike_sources,
        "aidor_reports": aidor_reports,
        "aidor_sources": aidor_sources,
        "elicitation_questions": elicitation_questions,
        "elicitation_files": elicitation_files,
    }


def measure_owner_questions(manifests, specs, json_art):
    design_packages = json_art["design_packages"]
    elicitation_files = json_art["elicitation_files"]
    if not (manifests or specs or design_packages or elicitation_files):
        return NA, {"status": NA, "sources": [], "detail": "no manifests, specs, design packages, or elicitation logs"}

    seen_ids = set()
    section_items = 0
    sources = []

    for path, text in manifests + specs:
        file_hits = False
        for qid in Q_ID_RE.findall(text):
            seen_ids.add(("qid", qid))
            file_hits = True
        for num in GRILL_Q_RE.findall(text):
            seen_ids.add(("grill", num))
            file_hits = True
        body = strip_section0(text)
        in_q_sec = False
        for line in body.splitlines():
            if line.startswith("#"):
                in_q_sec = bool(Q_HEADING_RE.match(line))
                continue
            if in_q_sec:
                m = TOP_LIST_ITEM_RE.match(line)
                if m and not Q_ID_RE.search(line):
                    section_items += 1
                    file_hits = True
        if file_hits:
            sources.append(path)

    hot_spot_count = 0
    hot_spot_ids = set()
    hot_spot_pkg_ids = set()
    unscoped_hot_spot_ids = set()
    for dp in design_packages:
        dp_pkg = str(dp.get("package_id") or "").strip().upper()
        hs = dp.get("hot_spots")
        if isinstance(hs, list):
            for item in hs:
                if not isinstance(item, dict):
                    continue
                raw_id = item.get("id")
                if isinstance(raw_id, str) and raw_id.strip():
                    norm_id = raw_id.strip().upper()
                    hot_spot_ids.add(norm_id)
                    if dp_pkg:
                        if (dp_pkg, norm_id) in hot_spot_pkg_ids:
                            continue
                        hot_spot_pkg_ids.add((dp_pkg, norm_id))
                    else:
                        unscoped_hot_spot_ids.add(norm_id)
                hot_spot_count += 1

    elicitation_count = 0
    seen_telemetry_by_pkg = set()
    seen_unscoped_telemetry_hs = set()
    seen_telemetry_any_hs = set()
    for eq in json_art["elicitation_questions"]:
        raw_hs_id = eq.get("hot_spot_id")
        if not (isinstance(raw_hs_id, str) and raw_hs_id.strip()):
            raw_hs_id = eq.get("hs_id")
        if isinstance(raw_hs_id, str) and raw_hs_id.strip():
            norm_hs_id = raw_hs_id.strip().upper()
            pkg_key = str(eq.get("package_id") or "").strip().upper()
            if pkg_key:
                already_in_dp = (
                    (pkg_key, norm_hs_id) in hot_spot_pkg_ids
                    or norm_hs_id in unscoped_hot_spot_ids
                )
            else:
                already_in_dp = norm_hs_id in hot_spot_ids
            if already_in_dp:
                continue
            if pkg_key == "":
                if norm_hs_id in seen_telemetry_any_hs:
                    continue
                seen_unscoped_telemetry_hs.add(norm_hs_id)
                seen_telemetry_any_hs.add(norm_hs_id)
            else:
                dedup_key = (pkg_key, norm_hs_id)
                if (
                    dedup_key in seen_telemetry_by_pkg
                    or norm_hs_id in seen_unscoped_telemetry_hs
                ):
                    continue
                seen_telemetry_by_pkg.add(dedup_key)
                seen_telemetry_any_hs.add(norm_hs_id)
        elicitation_count += 1

    sources.extend(json_art["design_sources"])
    sources.extend(elicitation_files)
    count = len(seen_ids) + section_items + hot_spot_count + elicitation_count
    unique_sources = sorted(set(sources))
    return count, {
        "status": "observed",
        "sources": unique_sources,
        "detail": "ids=%d section_items=%d hot_spots=%d elicitation=%d" % (
            len(seen_ids), section_items, hot_spot_count, elicitation_count
        ),
    }


def measure_gate_review_rounds(manifests, verdict_files):
    if not (manifests or verdict_files):
        return NA, {"status": NA, "sources": [], "detail": "no manifests or audit verdict files"}

    manifest_rounds = set()
    sources = []
    for path, text in manifests:
        body = strip_section0(text)
        before = len(manifest_rounds)
        for m in GATE_ROW_RE.finditer(body):
            if GATE_DONE_WORD_RE.search(m.group(2)):
                manifest_rounds.add(("row", path, m.group(1).upper()))
        for m in STATE_GATE_RE.finditer(body):
            for sm in STATE_APPROVED_RE.finditer(m.group(1)):
                manifest_rounds.add(("state", path, sm.group(1).strip().lower()))
        for m in GATE_LINE_RE.finditer(body):
            rnd = m.group(2) or "1"
            manifest_rounds.add(("line", path, m.group(1).upper(), rnd))
        if len(manifest_rounds) > before:
            sources.append(path)

    verdict_paths = [p for p, _ in verdict_files]
    sources.extend(verdict_paths)
    count = len(manifest_rounds) + len(verdict_paths)
    return count, {
        "status": "observed",
        "sources": sorted(set(sources)),
        "detail": "manifest_gates=%d audit_verdicts=%d" % (len(manifest_rounds), len(verdict_paths)),
    }


def measure_blocking_open_questions(json_art):
    design_packages = json_art["design_packages"]
    if not design_packages:
        return NA, {"status": NA, "sources": [], "detail": "no design package JSON found"}

    count = 0
    for dp in design_packages:
        hs = dp.get("hot_spots")
        if not isinstance(hs, list):
            continue
        for item in hs:
            if isinstance(item, dict) and item.get("severity") == "BLOCKING" and item.get("status") != "RESOLVED":
                count += 1
    return count, {
        "status": "observed",
        "sources": sorted(set(json_art["design_sources"])),
        "detail": "blocking hot_spots with status != RESOLVED across %d package(s)" % len(design_packages),
    }


def _extract_manifest_classes(text):
    """Extract (item_id, work_class) pairs from markdown tables in manifests."""
    pairs = []
    body = strip_section0(text)
    for line in body.splitlines():
        if not line.lstrip().startswith("|"):
            continue
        id_match = ITEM_ID_RE.search(line)
        if not id_match:
            continue
        item_id = id_match.group(1)
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        for cell in cells:
            cleaned = re.sub(r"^[`*]+|[`*]+$", "", cell).strip()
            tok = re.match(r"^(S|M|L|IRREVERSIBLE)\b", cleaned)
            if tok and tok.group(1) in CLASS_ORDER:
                pairs.append((item_id, tok.group(1)))
                break
    return pairs


def measure_class_escalation_rate(manifests, specs):
    if not (manifests or specs):
        return NA, {"status": NA, "sources": [], "detail": "no specs or manifests found"}

    item_classes = {}
    escalated_items = set()
    sources = []

    for path, text in manifests:
        pairs = _extract_manifest_classes(text)
        if pairs:
            sources.append(path)
        for item_id, cls in pairs:
            item_classes.setdefault(item_id, []).append(cls)

    spec_count_fallback = 0
    for path, text in specs:
        base_id = os.path.splitext(os.path.basename(path))[0]
        body = strip_section0(text)
        found_cls = None
        m_trans = WORK_CLASS_TRANSITION_RE.search(body)
        if m_trans:
            c_from = m_trans.group(1).upper()
            c_to = m_trans.group(2).upper()
            if CLASS_ORDER.get(c_to, -1) > CLASS_ORDER.get(c_from, -1):
                escalated_items.add(base_id)
                found_cls = c_to
        if found_cls is None:
            m_row = CLASS_ROW_RE.search(body)
            if m_row:
                found_cls = m_row.group(1)
        if found_cls is not None:
            item_classes.setdefault(base_id, []).append(found_cls)
            spec_count_fallback += 1
            sources.append(path)
        for em in ESCALATION_LINE_RE.finditer(body):
            c_from = em.group(1).upper()
            c_to = em.group(2).upper()
            if CLASS_ORDER.get(c_to, -1) > CLASS_ORDER.get(c_from, -1):
                escalated_items.add(base_id)
                sources.append(path)

    for item_id, seq in item_classes.items():
        for a, b in zip(seq, seq[1:]):
            if CLASS_ORDER[b] > CLASS_ORDER[a]:
                escalated_items.add(item_id)
                break

    denominator = len(item_classes)
    if denominator == 0:
        return NA, {"status": NA, "sources": [], "detail": "no declared work classes in specs or manifests"}

    rate = round(len(escalated_items) / float(denominator), 4)
    return rate, {
        "status": "observed",
        "sources": sorted(set(sources)),
        "detail": "escalated=%d items=%d" % (len(escalated_items), denominator),
    }


def measure_aidor_first_pass_rate(json_art):
    reports = json_art["aidor_reports"]
    if not reports:
        return NA, {"status": NA, "sources": [], "detail": "no AI-DoR design reports supplied"}

    passed = sum(1 for r in reports if r.get("passed") is True)
    rate = round(passed / float(len(reports)), 4)
    return rate, {
        "status": "observed",
        "sources": sorted(set(json_art["aidor_sources"])),
        "detail": "passed=%d rounds=%d" % (passed, len(reports)),
    }


def measure_spikes(json_art):
    design_packages = json_art["design_packages"]
    standalone = json_art["standalone_spikes"]

    all_spikes = []
    seen_keys = set()
    for dp in design_packages:
        spikes = dp.get("spikes")
        if not isinstance(spikes, list):
            continue
        for sp in spikes:
            if not isinstance(sp, dict):
                continue
            all_spikes.append(sp)
            if sp.get("exp_id") or sp.get("obs_id"):
                seen_keys.add((sp.get("exp_id"), sp.get("obs_id")))

    for sp in standalone:
        key = (sp.get("exp_id"), sp.get("obs_id"))
        if key != (None, None) and key in seen_keys:
            continue
        all_spikes.append(sp)
        if key != (None, None):
            seen_keys.add(key)

    sources = sorted(set(json_art["design_sources"] + json_art["spike_sources"]))
    if not design_packages and not all_spikes:
        na_meta = {"status": NA, "sources": [], "detail": "no design packages or spike records found"}
        return NA, na_meta, NA, dict(na_meta)

    spike_count = len(all_spikes)
    count_meta = {
        "status": "observed",
        "sources": sources,
        "detail": "spikes=%d" % spike_count,
    }

    throwaway = [sp for sp in all_spikes if sp.get("mode") == "throwaway_code_spike"]
    if not throwaway:
        disp_meta = {
            "status": NA,
            "sources": sources,
            "detail": "zero throwaway_code_spike records observed",
        }
        return spike_count, count_meta, NA, disp_meta

    discarded = sum(1 for sp in throwaway if sp.get("code_discarded") is True)
    rate = round(discarded / float(len(throwaway)), 4)
    disp_meta = {
        "status": "observed",
        "sources": sources,
        "detail": "discarded=%d throwaway=%d" % (discarded, len(throwaway)),
    }
    return spike_count, count_meta, rate, disp_meta


def _count_section_items(body, heading_re):
    """Count non-trivial list or table data rows inside a matching heading section."""
    lines = body.splitlines()
    in_sec = False
    found_sec = False
    items = 0
    for line in lines:
        if line.startswith("#"):
            if in_sec:
                in_sec = False
            if heading_re.match(line):
                in_sec = True
                found_sec = True
            continue
        if not in_sec:
            continue
        stripped = line.strip()
        if not stripped or stripped.startswith("|---") or stripped.startswith("|-"):
            continue
        m_list = LIST_ITEM_RE.match(line)
        if m_list:
            payload = m_list.group(1).strip().lower()
            if payload not in ("none", "none.", "zero", "0", "n/a", "-"):
                items += 1
        elif stripped.startswith("|") and not stripped.lower().startswith("| id ") and not stripped.lower().startswith("| # "):
            items += 1
    return found_sec, items


def measure_post_handoff_design_defects(handoffs, verdict_files, report_files, exec_entry):
    exec_defects = None
    if isinstance(exec_entry, dict):
        em = exec_entry.get("metrics")
        if isinstance(em, dict):
            for key in ("post_handoff_design_defects", "design_defects"):
                if is_number(em.get(key)):
                    exec_defects = int(em[key])
                    break

    if not (handoffs or verdict_files or report_files) and exec_defects is None:
        return NA, {"status": NA, "sources": [], "detail": "no handoff, audit verdict/report, or execution defect data"}

    sources = []
    handoff_defects = 0
    for path, text in handoffs:
        sources.append(path)
        body = strip_section0(text)
        explicit = DEFECT_COUNT_RE.findall(body)
        if explicit:
            handoff_defects += sum(int(x) for x in explicit)
        else:
            found_sec, items = _count_section_items(body, DEFECT_SECTION_RE)
            if found_sec:
                handoff_defects += items

    audit_defects = 0
    for path, text in verdict_files + report_files:
        sources.append(path)
        body = strip_section0(text)
        for block in ENVELOPE_BLOCK_RE.findall(body):
            try:
                env = json.loads(block)
            except ValueError:
                continue
            if isinstance(env, dict):
                val = env.get("post_handoff_design_defects")
                if is_number(val):
                    audit_defects += int(val)
                elif isinstance(env.get("design_defects"), list):
                    audit_defects += len(env["design_defects"])
        audit_defects += len(DEFECT_TAG_RE.findall(body))

    count = handoff_defects + audit_defects + (exec_defects or 0)
    return count, {
        "status": "observed",
        "sources": sorted(set(sources)),
        "detail": "handoff=%d audits=%d exec=%s" % (
            handoff_defects, audit_defects, exec_defects if exec_defects is not None else NA
        ),
    }


def measure_scope_deviations(handoffs, report_files, skipped):
    envelopes = []
    sources = []

    for path, text in report_files:
        blocks = ENVELOPE_BLOCK_RE.findall(text)
        for block in blocks:
            try:
                env = json.loads(block)
            except ValueError:
                skipped.append({"path": path, "reason": "broken JSON in report envelope"})
                continue
            if isinstance(env, dict) and isinstance(env.get("deviations"), list):
                envelopes.append(env)
                sources.append(path)

    handoff_counts = []
    for path, text in handoffs:
        sources.append(path)
        body = strip_section0(text)
        nums = [int(x) for x in DEV_COUNT_AFTER_RE.findall(body)]
        nums.extend(int(x) for x in DEV_COUNT_BEFORE_RE.findall(body))
        if nums:
            handoff_counts.append(sum(nums))
        else:
            found_sec, items = _count_section_items(body, DEV_SECTION_RE)
            if found_sec:
                handoff_counts.append(items)

    if not envelopes and not handoffs:
        return NA, {"status": NA, "sources": [], "detail": "no audit report envelopes or handoff files"}

    env_count = sum(len(env["deviations"]) for env in envelopes) if envelopes else None
    hoff_count = sum(handoff_counts) if handoff_counts else None

    if env_count is not None and hoff_count is not None:
        count = max(env_count, hoff_count)
    elif env_count is not None:
        count = env_count
    elif hoff_count is not None:
        count = hoff_count
    else:
        count = 0

    return count, {
        "status": "observed",
        "sources": sorted(set(sources)),
        "detail": "envelopes=%s handoff=%s" % (
            env_count if env_count is not None else NA,
            hoff_count if hoff_count is not None else NA,
        ),
    }


def load_execution_report(path):
    if not os.path.isfile(path):
        return None, "execution report does not exist: %s" % path
    try:
        with open(path, "r", encoding="utf-8", errors="strict") as fh:
            raw = fh.read()
    except (OSError, IOError, ValueError) as exc:
        return None, "cannot read execution report %s: %s" % (path, exc.__class__.__name__)
    try:
        data = json.loads(raw)
    except ValueError:
        return None, "invalid JSON in execution report: %s" % path
    if not isinstance(data, dict) or not isinstance(data.get("engagements"), list):
        return None, "execution report must be a JSON object with an 'engagements' list: %s" % path
    for entry in data["engagements"]:
        if not isinstance(entry, dict) or not isinstance(entry.get("name"), str) or not isinstance(entry.get("metrics"), dict):
            return None, "invalid engagement entry in execution report: %s" % path
    return data, None


def validate_design_report_paths(paths):
    for path in paths:
        if not os.path.isfile(path):
            return "design report does not exist: %s" % path
        try:
            with open(path, "r", encoding="utf-8", errors="strict") as fh:
                raw = fh.read()
        except (OSError, IOError, ValueError) as exc:
            return "cannot read design report %s: %s" % (path, exc.__class__.__name__)
        stripped = raw.strip()
        if not stripped:
            return "empty design report: %s" % path
        try:
            json.loads(stripped)
        except ValueError:
            # Allow JSONL files where every non-empty line parses as JSON.
            for lineno, line in enumerate(raw.splitlines(), 1):
                part = line.strip()
                if not part:
                    continue
                try:
                    json.loads(part)
                except ValueError:
                    return "invalid JSON in design report %s (line %d)" % (path, lineno)
    return None


def analyze_engagement(eng_dir, design_reports=(), execution_report_path=None):
    if not os.path.isdir(eng_dir):
        return None, "engagement directory does not exist: %s" % eng_dir

    err = validate_design_report_paths(design_reports)
    if err:
        return None, err

    exec_data = None
    if execution_report_path:
        exec_data, exec_err = load_execution_report(execution_report_path)
        if exec_err:
            return None, exec_err

    engagement_id = os.path.basename(os.path.abspath(eng_dir)) or eng_dir
    skipped = []

    def load_md_list(paths):
        loaded = []
        for path in paths:
            text = read_text(path, skipped)
            if text is not None:
                loaded.append((path, text))
        return loaded

    manifests = load_md_list(sorted_glob(eng_dir, "manifest*.md"))
    handoffs = load_md_list(sorted_glob(eng_dir, "handoff*.md"))
    specs = load_md_list(sorted_glob(os.path.join(eng_dir, "specs"), "*.md"))
    audits_dir = os.path.join(eng_dir, "audits")
    verdict_files = load_md_list(sorted_glob(audits_dir, "*-verdict.md"))
    report_files = load_md_list(sorted_glob(audits_dir, "*-report.md"))

    json_art = collect_json_artifacts(eng_dir, design_reports, skipped)

    exec_entry = None
    if exec_data is not None:
        matches = [e for e in exec_data["engagements"] if e.get("name") == engagement_id]
        if matches:
            exec_entry = matches[0]

    metrics = {}
    metric_sources = {}

    metrics["owner_questions"], metric_sources["owner_questions"] = measure_owner_questions(
        manifests, specs, json_art
    )
    metrics["gate_review_rounds"], metric_sources["gate_review_rounds"] = measure_gate_review_rounds(
        manifests, verdict_files
    )
    metrics["blocking_open_questions"], metric_sources["blocking_open_questions"] = (
        measure_blocking_open_questions(json_art)
    )
    metrics["class_escalation_rate"], metric_sources["class_escalation_rate"] = (
        measure_class_escalation_rate(manifests, specs)
    )
    metrics["aidor_first_pass_rate"], metric_sources["aidor_first_pass_rate"] = (
        measure_aidor_first_pass_rate(json_art)
    )
    (
        metrics["spike_count"],
        metric_sources["spike_count"],
        metrics["spike_disposal_rate"],
        metric_sources["spike_disposal_rate"],
    ) = measure_spikes(json_art)
    metrics["post_handoff_design_defects"], metric_sources["post_handoff_design_defects"] = (
        measure_post_handoff_design_defects(handoffs, verdict_files, report_files, exec_entry)
    )
    metrics["scope_deviations"], metric_sources["scope_deviations"] = measure_scope_deviations(
        handoffs, report_files, skipped
    )

    report = {
        "tool": "predev_bench",
        "engagement_id": engagement_id,
        "engagement_dir": eng_dir,
        "metrics": metrics,
        "metric_sources": metric_sources,
        "skipped": skipped,
    }

    if exec_data is not None:
        if exec_entry is not None:
            comp_entry = {
                "matched": True,
                "execution_report": execution_report_path,
                "predev": dict(metrics),
                "execution": dict(exec_entry["metrics"]),
            }
        else:
            comp_entry = {
                "matched": False,
                "execution_report": execution_report_path,
                "available_engagements": [e["name"] for e in exec_data["engagements"]],
                "predev": dict(metrics),
                "execution": NA,
            }
        report["execution_comparison"] = {engagement_id: comp_entry}

    return report, None


def render(report):
    lines = ["engagement | " + " | ".join(METRIC_KEYS)]
    m = report["metrics"]
    lines.append(report["engagement_id"] + " | " + " | ".join(str(m[k]) for k in METRIC_KEYS))
    for k in METRIC_KEYS:
        if m[k] == NA:
            lines.append("n/a %s: %s" % (k, report["metric_sources"][k]["detail"]))
    if "execution_comparison" in report:
        eid = report["engagement_id"]
        comp = report["execution_comparison"][eid]
        lines.append("execution_comparison[%s]: matched=%s" % (eid, comp["matched"]))
        if comp["matched"] and isinstance(comp["execution"], dict):
            exec_parts = ["%s=%s" % (k, comp["execution"][k]) for k in sorted(comp["execution"])]
            lines.append("execution: " + ", ".join(exec_parts))
    for item in report["skipped"]:
        lines.append("skipped: %s (%s)" % (item["path"], item["reason"]))
    return "\n".join(lines)


def emit(text):
    sys.stdout.write(text.encode("ascii", "backslashreplace").decode("ascii") + "\n")


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Measure Pre-Dev friction metrics per engagement offline (sibling to friction_bench.py)."
    )
    ap.add_argument("engagement_dir", help="path to one engagement folder under planning/")
    ap.add_argument(
        "--design-report",
        action="append",
        default=[],
        help="path to an AI-DoR / design report JSON file (repeatable)",
    )
    ap.add_argument(
        "--execution-report",
        default=None,
        help="path to a friction_bench.py JSON report to link by engagement_id",
    )
    ap.add_argument("--json", action="store_true", help="print one JSON object")
    args = ap.parse_args(argv)
    report, err = analyze_engagement(
        args.engagement_dir,
        design_reports=args.design_report,
        execution_report_path=args.execution_report,
    )
    if report is None:
        sys.stderr.write(err.encode("ascii", "backslashreplace").decode("ascii") + "\n")
        return 2
    emit(
        json.dumps(report, indent=1, sort_keys=True, ensure_ascii=True)
        if args.json
        else render(report)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
