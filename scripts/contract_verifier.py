#!/usr/bin/env python3
"""Verify a staged contract against the repository's real acceptance gates.

Why it exists. `ContractValidator` checks a contract's *shape*: that an H2 carries
`spec_markdown`, a `tool_schema` and six named exit conditions. That is necessary and
nowhere near sufficient. A real run produced an H2 whose fields were all present and
whose spec was 8,646 characters of genuine work - and which scored **80
(PRODUCTION-READY)** when the H1 that authorised it declared, as its acceptance
criterion, `loop_auditor.py --min-score 90`. Nobody ran that criterion. The contract
was committed as a success.

Declaring machine-checkable acceptance criteria and never executing them is the same
defect this repository's audit found everywhere else: a gate that checks what is easy
instead of what matters.

This module closes that. It materialises the artifact a contract carries and runs the
repository's own merge gate over it - `loop_auditor.py` for an agent spec, the score
thresholds for a prompt package - and reports PASS or FAIL with findings.

Division of labour, deliberately: **deterministic acceptance runs here, in code**;
adversarial judgement stays with the `security-audit` agent step. Algorithm over AI
means the checkable part is not delegated to a model.

Python 3.8+ standard library only. Offline. No LLM calls.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

#: The repository's merge gate for agent specifications.
DEFAULT_AGENT_MIN_SCORE = 90

#: Relevance and faithfulness floor for a prompt package.
DEFAULT_EVAL_FLOOR = 0.85

LOOP_AUDITOR = os.path.join("skills", "agentic-system-architect", "scripts",
                            "loop_auditor.py")


class VerificationResult(object):
    def __init__(self, contract_type, passed, findings=None, measurements=None):
        self.contract_type = contract_type
        self.passed = passed
        self.findings = findings or []
        self.measurements = measurements or {}

    def as_dict(self):
        return {
            "contract_type": self.contract_type,
            "passed": self.passed,
            "findings": self.findings,
            "measurements": self.measurements,
        }


def _run_loop_auditor(spec_text, repo_root, min_score):
    """Materialise a spec and score it with the repository's own auditor.

    The spec lives inside the contract as text, so it has to be written somewhere
    before the gate can read it. A temporary file keeps the check honest without
    creating an artifact the engagement did not authorise.
    """
    # Absolute, because the two uses below disagree otherwise: `isfile` resolves
    # against the current directory while the subprocess resolves the same
    # relative path against `cwd=repo_root`. A relative root therefore passed the
    # existence check and then ran an auditor one level too high, surfacing as
    # "loop_auditor produced no parseable JSON" - a message about the wrong thing.
    repo_root = os.path.abspath(repo_root)
    auditor = os.path.join(repo_root, LOOP_AUDITOR)
    if not os.path.isfile(auditor):
        return None, ["loop_auditor.py not found at %s; cannot verify the agent "
                      "specification" % auditor]

    tmp_dir = tempfile.mkdtemp(prefix="contract-verify-")
    spec_path = os.path.join(tmp_dir, "candidate-agent.md")
    try:
        with open(spec_path, "w", encoding="utf-8") as fh:
            fh.write(spec_text)
        proc = subprocess.run(
            [sys.executable, auditor, spec_path, "--json"],
            cwd=repo_root, capture_output=True, text=True, timeout=120)
        try:
            report = json.loads(proc.stdout)
        except ValueError:
            return None, ["loop_auditor produced no parseable JSON: %s"
                          % (proc.stderr or proc.stdout)[:200]]
        return report, []
    except (OSError, subprocess.SubprocessError) as exc:
        return None, ["could not run loop_auditor: %s" % exc]
    finally:
        try:
            os.remove(spec_path)
            os.rmdir(tmp_dir)
        except OSError:
            pass


def spec_components(payload):
    """Normalise an H2 payload into [(label, spec_markdown)].

    One step can own several components - the inventory assigned two agents to
    `design-agents` - and the envelope is one per task, because `staged_artifacts`
    keys on task_id and the canonical primitive returns a single envelope. So the
    components travel inside the payload, enumerated.

    A payload without a `components` list is read as a single component, which
    keeps every artifact produced before this shape existed valid.

    One reader, deliberately: the last field with two shapes ended up with two
    readers that disagreed, and each rejected work the other accepted.
    """
    components = payload.get("components")
    if isinstance(components, list) and components:
        out = []
        for index, component in enumerate(components, 1):
            if not isinstance(component, dict):
                continue
            label = component.get("agent_name") or "component-%d" % index
            out.append((str(label), component.get("spec_markdown")))
        return out
    return [(str(payload.get("agent_name") or "component-1"),
             payload.get("spec_markdown"))]


def verify_h2(payload, repo_root, min_score=DEFAULT_AGENT_MIN_SCORE):
    """Every agent spec in the package must reach HARDENED on its own.

    Scored per component, not over the concatenation. A package carrying two
    specs used to be audited as one document, so a single number covered both -
    and a HARDENED component could carry an unsafe one over the line on the
    average. The live auditor reported exactly that shape: "loop_auditor.py
    scores both agent specs at 80/100".
    """
    components = spec_components(payload)
    if not components:
        return VerificationResult("H2", False, ["the package declares no components"])

    findings = []
    measurements = {}
    scores = []
    for label, spec in components:
        if not isinstance(spec, str) or not spec.strip():
            findings.append("component '%s' carries no spec_markdown; there is "
                            "nothing to audit" % label)
            continue

        report, errors = _run_loop_auditor(spec, repo_root, min_score)
        if report is None:
            findings.extend("component '%s': %s" % (label, e) for e in errors)
            continue

        score = report.get("score", 0)
        grade = report.get("grade", "UNKNOWN")
        scores.append(score)
        measurements["%s.score" % label] = score
        measurements["%s.grade" % label] = grade
        if score < min_score:
            findings.append(
                "component '%s' scored %s (%s); the acceptance criterion is "
                ">= %d (HARDENED)" % (label, score, grade, min_score))
            for category in report.get("categories", []) or []:
                earned = category.get("earned")
                maximum = category.get("max")
                if earned is not None and maximum and earned < maximum:
                    findings.append("  %s %s: %s/%s" % (
                        label, category.get("name", "?"), earned, maximum))

    # The package's score is its weakest component. An average would let a
    # HARDENED spec pay for an unsafe one, which is the failure being closed.
    if scores:
        measurements["score"] = min(scores)
        measurements["components_audited"] = len(scores)
    return VerificationResult("H2", not findings, findings, measurements)


def baseline_score_groups(scores):
    """Normalise `baseline_scores` into [(label, {metric: value})].

    Two shapes are in circulation and both are legitimate: a flat
    {metric: value} for a single prompt package, and a nested
    {agent: {metric: value}} when one package covers several agents.

    This lives in one place because the last time it did not, the two readers
    disagreed and each punished a different producer. First the acceptance gate
    read only the nested form, so a flat H3 measured nothing and failed on "no
    numeric values reported". Then that gate was taught both shapes and staging
    was not, so a live agent returning the nested form - every score between
    0.88 and 0.93 against a floor of 0.85 - was rejected with "baseline scores
    below the 0.85 acceptance threshold", which was simply untrue: the flat
    lookup found no key and read 0.0.

    Every reader of this field calls this function. Adding a third shape means
    changing one place, and no reader can drift from another again.
    """
    if not isinstance(scores, dict) or not scores:
        return []

    def _has_metrics(entry):
        return isinstance(entry, dict) and any(
            isinstance(entry.get(m), (int, float))
            for m in ("relevance", "faithfulness"))

    if _has_metrics(scores):
        return [("baseline", scores)]

    # Search downward for the groups that actually carry metrics, rather than
    # assuming they sit at a fixed depth. A live producer returned
    # {"by_component": {agent: {...}}, "overall": {...}, "non_blocking_note": ...}
    # - a correct report, with both agents above the floor - and a fixed-depth
    # reader treated "by_component" and "overall" as if they were the agents,
    # found no metrics in them, and rejected sound work. Third shape of this one
    # field, third rejection.
    found = []
    stack = [(name, value) for name, value in scores.items()]
    while stack:
        name, value = stack.pop(0)
        if _has_metrics(value):
            found.append((str(name), value))
        elif isinstance(value, dict):
            stack.extend((child_name, child) for child_name, child in value.items()
                         if isinstance(child, dict))
    return found


def verify_h3(payload, repo_root, floor=DEFAULT_EVAL_FLOOR):
    """Every reported baseline must clear the floor, for every agent covered."""
    scores = payload.get("baseline_scores")
    if not isinstance(scores, dict) or not scores:
        return VerificationResult("H3", False, ["baseline_scores is missing or empty"])

    groups = baseline_score_groups(scores)

    findings = []
    measured = {}
    for name, entry in groups:
        for metric in ("relevance", "faithfulness"):
            value = entry.get(metric)
            if isinstance(value, (int, float)):
                measured["%s.%s" % (name, metric)] = value
                if value < floor:
                    findings.append("%s %s = %s, below the %s acceptance floor"
                                    % (name, metric, value, floor))
    if not measured:
        findings.append("no numeric relevance or faithfulness values were reported")
    return VerificationResult("H3", not findings, findings, measured)


def verify_h7(payload, repo_root):
    """An integration step must prove it integrated, not merely that it ran.

    `integrate` declared no outputs, so there was no contract to check and the
    engine marked it SUCCEEDED because the process exited cleanly. On the first
    live run of that step the architect assembled the files, ran the audit
    itself, found the step's own success predicate unmet and **deliberately did
    not commit** - reporting exactly that. The ledger recorded SUCCEEDED.

    An agent that integrates correctly and one that decides not to integrate
    were indistinguishable to the engine, in the one step that cannot be undone.
    This is what makes "I finished" and "I did it" different states.

    A refusal is a legitimate outcome and must be legible: `integrated: false`
    with `blocked_by` populated is a well-formed record of a considered decision.
    It simply does not let the graph advance.
    """
    findings = []
    files = payload.get("files_written")
    if not isinstance(files, list) or not files:
        findings.append("files_written is empty; nothing was assembled")

    target = str(payload.get("target_path") or "").strip()
    committable = target_is_committable(target, repo_root)

    integrated = payload.get("integrated")
    if integrated is not True:
        reasons = payload.get("blocked_by") or []
        if reasons:
            findings.append("the integration was not performed; the step "
                            "reported %d blocking condition(s)" % len(reasons))
            findings.extend("  blocked by: %s" % str(r)[:200] for r in reasons)
        else:
            findings.append("integrated is not true and no blocking condition "
                            "was given; an integration that did not happen must "
                            "say why")
    elif committable and not str(payload.get("commit_sha") or "").strip():
        findings.append("integrated is true but no commit_sha is recorded; the "
                        "claim cannot be checked against the repository")

    return VerificationResult(
        "H7", not findings, findings,
        {"files_written": len(files) if isinstance(files, list) else 0,
         "integrated": bool(integrated),
         "target_committable": committable,
         "commit_sha": str(payload.get("commit_sha") or "")[:12]})


def target_is_committable(target_path, repo_root):
    """Whether the repository's own policy allows committing this path.

    Asked of git rather than of the agent. The brief targeted
    `ecosystems/_local/<project>/` while `.gitignore` marks that tree "never
    committed", and the integrate step demanded a commit - so the step was
    impossible as specified and three live attempts correctly refused it, each
    citing the policy. An agent cannot resolve a contradiction in its own task;
    the system has to know which kind of destination it is dealing with.

    A private destination is integrated by materialising the files where they
    live. A public one is integrated by committing them. Requiring a sha for
    both meant the private case could never pass.
    """
    if not target_path:
        return True
    try:
        proc = subprocess.run(
            ["git", "check-ignore", "-q", target_path.rstrip("/") + "/probe"],
            cwd=os.path.abspath(repo_root), capture_output=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        # Unknown means treated as committable: the stricter of the two, since
        # it still demands a sha rather than waiving the requirement silently.
        return True
    return proc.returncode != 0


def _h7_refusal(payload):
    """An integration record that says the integration did not happen."""
    if payload.get("integrated") is True:
        return None
    reasons = [str(r).strip() for r in (payload.get("blocked_by") or [])
               if str(r).strip()]
    if reasons:
        return "declined to integrate: %s" % "; ".join(r[:200] for r in reasons)
    return "did not integrate and gave no blocking condition"


#: Contract types that can record a considered decision NOT to act, each with
#: the function that recognises one. Only a decision about an action belongs
#: here; a producer that failed to build something is not refusing anything.
REFUSAL_DETECTORS = {
    "H7": _h7_refusal,
}


def refusal_reason(contract_type, payload):
    """Why this contract declines to proceed, or None when it does not decline.

    A refusal is a decision, not a defect, and the difference decides where the
    work goes next. A defect goes back to its producer; a refusal goes to a human.
    Mixing the two up turned a refusal into an integration on the full live run.
    The first `integrate` attempt declined because two open risks had not been
    accepted "at the human gate". It could not see that they had been, because
    the decision never reached it. `verify_h7` failed the record, and the
    remediation loop sent it back with "Patch only what the defects below name".
    The second attempt integrated, calling the machine's rejection "the
    acceptance of record for this step". The outcome matched the human's real
    decision by accident. The same path would have pushed an integration the
    human had never accepted.

    `verify_h7` still fails a refusal, which keeps the graph from advancing. This
    function is what stops the engine from treating that failure as a fixable
    defect.
    """
    detector = REFUSAL_DETECTORS.get(str(contract_type or "").split("_")[0].upper())
    if detector is None or not isinstance(payload, dict):
        return None
    return detector(payload)


def verify_h5(payload, repo_root):
    """A handoff certifies closure only with an empty deviations list."""
    deviations = payload.get("deviations")
    if deviations:
        return VerificationResult(
            "H5", False,
            ["deviations is not empty (%d entr%s); the engagement cannot be "
             "certified closed" % (len(deviations),
                                   "y" if len(deviations) == 1 else "ies")])
    return VerificationResult("H5", True)


def verify_h1(payload, repo_root):
    """An inventory is only actionable if every row can be assigned and judged."""
    components = payload.get("components")
    if not isinstance(components, list) or not components:
        return VerificationResult("H1", False, ["components is missing or empty"])

    findings = []
    for index, component in enumerate(components, 1):
        if not isinstance(component, dict):
            findings.append("component #%d is not an object" % index)
            continue
        label = component.get("id") or "#%d" % index
        for field in ("assigned_role", "acceptance_criteria"):
            value = component.get(field)
            # A list is as valid as a string, and better: a component usually
            # has several acceptance criteria. Demanding a string rejected an H1
            # that declared each criterion as a runnable command - and said
            # "declares no acceptance_criteria", which was false. The producer
            # retried three times against a message describing a problem it did
            # not have, scoring 0, 0, 0. A rejection that misnames the defect
            # cannot be remediated.
            if isinstance(value, str):
                present = bool(value.strip())
            elif isinstance(value, (list, tuple)):
                present = any(str(v).strip() for v in value)
            else:
                present = False
            if not present:
                findings.append(
                    "component '%s' declares no usable %s (found %s); an "
                    "unassigned component cannot be produced and an unjudgeable "
                    "one cannot be closed"
                    % (label, field,
                       "nothing" if value is None
                       else "an empty %s" % type(value).__name__))
    return VerificationResult("H1", not findings, findings,
                              {"components": len(components)})


#: Verdicts an auditor may return. PASS_WITH_RISKS exists because the previous
#: two-value choice forced a dishonest decision: an adversarial reviewer looking
#: at an agent that reads pull-request diffs will always find an untrusted-input
#: path, since that is what reviewing a diff IS. With only PASS and FAIL it had
#: to either understate what it found or block work that was acceptable. It
#: chose to block, six times out of six, and nothing could ever ship.
VERDICT_PASS = "PASS"
VERDICT_PASS_WITH_RISKS = "PASS_WITH_RISKS"
VERDICT_FAIL = "FAIL"

#: The single definition of what an H4 may say. Staging and the acceptance gate
#: both read it. They used to each carry their own list, and adding a verdict to
#: one left the other rejecting it a step earlier - the fifth time two readers of
#: one contract field disagreed here.
VALID_H4_VERDICTS = frozenset(
    (VERDICT_PASS, VERDICT_PASS_WITH_RISKS, VERDICT_FAIL))

#: Severities that block regardless of the verdict. This is the policy line: a
#: CRITICAL is not a risk to accept, it is a defect to fix. Everything else is a
#: judgement about acceptable risk, and that judgement belongs to the human at
#: the gate - not to a threshold that made shipping impossible.
BLOCKING_SEVERITIES = ("CRITICAL",)

#: Severities carried to the human gate as declared, accepted risk.
RISK_SEVERITIES = ("HIGH", "MEDIUM")


def finding_text(finding):
    """The prose of a finding, whatever the auditor called the field.

    A live auditor used `finding`; this module read `description`; the risks
    reached the human gate with empty text. A risk nobody can read is not a
    declared risk, it is a number. The field name is also stated in the dispatch
    note now, but reading both is what makes the report survive either choice.
    """
    for key in ("description", "finding", "detail", "summary", "text"):
        value = finding.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return ""


def outstanding_risks(payload):
    """Every HIGH or MEDIUM finding of an audit verdict, each with a stable id.

    One definition, read by the acceptance gate, which surfaces the risks, and by
    the approval code, which makes a human accept each one by id. The ids a human
    types at the gate have to be the ids the gate reported. Two readers of one
    contract field have disagreed five times in this codebase.

    The id is the auditor's own `defect_id` when it gave one. Otherwise it is
    RISK-nnn, numbered by position among the risks. Position is stable because an
    approval binds the checksum of the exact verdict it covers: a reordered
    verdict is a different verdict, and the old approval is void anyway. A
    repeated id gets a suffix, so accepting one risk can never cover two.
    """
    risks = []
    seen = {}
    for finding in payload.get("findings") or []:
        if not isinstance(finding, dict):
            continue
        severity = str(finding.get("severity", "")).upper()
        if severity not in RISK_SEVERITIES:
            continue
        risk_id = (str(finding.get("defect_id") or "").strip()
                   or "RISK-%03d" % (len(risks) + 1))
        if risk_id in seen:
            seen[risk_id] += 1
            risk_id = "%s-%d" % (risk_id, seen[risk_id])
        else:
            seen[risk_id] = 1
        risks.append({"risk_id": risk_id,
                      "severity": severity,
                      "component": str(finding.get("component", "")),
                      "finding": finding_text(finding)[:400]})
    return risks


def verify_h4(payload, repo_root, min_score=DEFAULT_AGENT_MIN_SCORE):
    """Apply the acceptance POLICY to an audit verdict.

    The distinction this function exists to draw: "the auditor found something"
    and "the work is unacceptable" are different statements, and treating them as
    one made the gate unsatisfiable. Measured over six live audits of the same
    package: every one returned FAIL, none ever returned PASS, and the scores did
    not converge (58 -> 38 -> 52) because each audit re-derived a fresh finding
    set rather than closing the previous one.

    So: a CRITICAL blocks. Anything less is a risk the human accepts or refuses
    at the gate, recorded in `measurements["accepted_risks"]` so the decision is
    made with the findings in hand rather than hidden behind a passing score.

    The contract types to reopen still travel in
    `measurements["remediation_targets"]` when the work does go back.
    """
    verdict = str(payload.get("verdict", "")).upper()
    score = payload.get("score")
    findings_in = [f for f in (payload.get("findings") or [])
                   if isinstance(f, dict)]

    def _sev(finding):
        return str(finding.get("severity", "")).upper()

    blocking = [f for f in findings_in if _sev(f) in BLOCKING_SEVERITIES]
    risks = outstanding_risks(payload)

    findings = []
    if verdict == VERDICT_FAIL:
        findings.append("the auditor returned FAIL; it judges these components "
                        "not fit to integrate")
    elif verdict not in (VERDICT_PASS, VERDICT_PASS_WITH_RISKS):
        findings.append("audit verdict is %s; expected one of PASS, "
                        "PASS_WITH_RISKS or FAIL" % (verdict or "missing"))
    if isinstance(score, (int, float)):
        if score < min_score and verdict == VERDICT_PASS:
            # Only a clean PASS is held to the floor. A PASS_WITH_RISKS is
            # already saying the score reflects risks being carried forward.
            findings.append("audit score %s is below the %d acceptance floor "
                            "for an unqualified PASS; return PASS_WITH_RISKS if "
                            "the outstanding findings are acceptable"
                            % (score, min_score))
    elif score is not None:
        # Said out loud rather than swallowed. Told not to re-derive the
        # deterministic scores, a live auditor put an explanatory object in
        # `score`; every reader then defaulted it to 0 in silence, so the ledger
        # recorded a zero the auditor never gave. A field that is not the type
        # it must be is a finding, not a default.
        findings.append("audit score is %s, not a number; the engine cannot "
                        "record a verdict it cannot read. Put the numeric score "
                        "in `score` and any breakdown in `score_breakdown`"
                        % type(score).__name__)
    for finding in blocking:
        findings.append("%s finding on %s: %s" % (
            _sev(finding),
            finding.get("component", "unspecified component"),
            finding_text(finding)[:200]))

    measurements = {"verdict": verdict,
                    "blocking_findings": len(blocking),
                    "accepted_risks": len(risks)}
    if isinstance(score, (int, float)):
        measurements["score"] = score
    # Structured, not flattened. The defect report handed to a producer used to
    # stamp every entry MAJOR, so an auditor reporting 2 CRITICAL, 2 HIGH,
    # 2 MEDIUM and 2 LOW arrived as eight identical items and nothing could be
    # prioritised.
    if blocking:
        measurements["blocking_details"] = [
            {"defect_id": f.get("defect_id") or "SEC-%03d" % (i + 1),
             "severity": _sev(f),
             "component": f.get("component", ""),
             "finding": finding_text(f)[:400]}
            for i, f in enumerate(blocking)]
    if risks:
        # Surfaced for the human gate: accepted risk is only accepted if someone
        # saw it. A passing score that hides two HIGH findings is worse than a
        # rejection, because it ends the conversation.
        measurements["risk_details"] = [
            {"defect_id": r["risk_id"], "severity": r["severity"],
             "component": r["component"], "finding": r["finding"]}
            for r in risks]
    targets = remediation_targets(payload)
    if targets:
        measurements["remediation_targets"] = targets

    return VerificationResult("H4", not findings, findings, measurements)


#: Contract-type prefixes an H4 finding can name, e.g. "H2 - cs-pr-reviewer.md".
_TARGET_RE = re.compile(r"\b(H[1-5])\b")


def remediation_targets(payload):
    """What an H4's findings point back at, in first-seen order.

    Returns contract types ("H2") and component names ("cs-pr-reviewer") mixed;
    the engine resolves either to the task that produced it.

    Both forms are read because only one used to be, and a live run showed which
    one the auditor actually writes. The prompt asks findings to name the
    component; the auditor duly wrote `"component": "cs-pr-reviewer"`; and this
    matched only `H[1-5]`, found nothing, and the loop remediated the auditor
    instead of reopening the producers. The prompt asked for one thing and the
    parser wanted another, so now it accepts what was asked for.
    """
    seen = []
    for finding in payload.get("findings") or []:
        if not isinstance(finding, dict):
            continue
        for field in ("component", "contract_type", "target", "target_component"):
            value = str(finding.get(field, "")).strip()
            if not value:
                continue
            match = _TARGET_RE.search(value)
            token = match.group(1) if match else value.split()[0].strip(":,;")
            if token and token not in seen:
                seen.append(token)
            break
    return seen


def declared_agents(payload, contract_type):
    """Agent names a contract covers, however that contract lists them."""
    names = set()
    if contract_type == "H2":
        for component in (payload.get("components") or [payload]):
            if isinstance(component, dict) and component.get("agent_name"):
                names.add(str(component["agent_name"]))
        return names
    value = payload.get("agent_name")
    if isinstance(value, list):
        names.update(str(v) for v in value)
    elif value:
        names.add(str(value))
    prompts = payload.get("system_prompt")
    if isinstance(prompts, dict):
        names.update(str(k) for k in prompts)
    return names


def agent_exit_conditions(payload, contract_type):
    """agent_name -> declared exit conditions, for contracts that declare them."""
    out = {}
    if contract_type == "H2":
        for component in (payload.get("components") or [payload]):
            if not isinstance(component, dict):
                continue
            name = component.get("agent_name")
            conditions = component.get("exit_conditions")
            if name and isinstance(conditions, dict):
                out[str(name)] = conditions
        return out
    conditions = payload.get("exit_conditions")
    if isinstance(conditions, dict):
        # Either {agent: {...}} or a single agent's conditions.
        if all(isinstance(v, dict) for v in conditions.values()) and conditions:
            return {str(k): v for k, v in conditions.items()}
        name = payload.get("agent_name")
        if isinstance(name, str):
            out[name] = conditions
    return out


def verify_cross_contract(contracts):
    """Check that contracts describing the same agents agree about them.

    `design-agents` and `engineer-prompts` run in parallel and both describe the
    same agents - one as a specification, the other as a deployed prompt - and
    nothing compared them. They diverged every single round, and each divergence
    cost an audit to discover: H2 let the consolidator read the diff while H3
    forbade it absolutely; once that was fixed, H2 declared a budget of 8 tool
    calls and 5 minutes while H3's prompt said 5 calls and 90 seconds.

    Two contracts stating different things about one agent means one of them is
    not true of the thing that ships. That is a defect, it is deterministic, and
    paying a model to notice it is the wrong tool - this repository's own rule is
    algorithm over AI wherever the check is decidable.

    `contracts` is the list the engine attaches to a consumer step.
    """
    by_type = {}
    for contract in contracts or []:
        ctype = str(contract.get("contract_type", "")).split("_")[0].upper()
        by_type.setdefault(ctype, []).append(contract.get("payload") or {})
    if "H2" not in by_type or "H3" not in by_type:
        return VerificationResult("CROSS", True)

    findings = []
    h2_agents, h3_agents = set(), set()
    for payload in by_type["H2"]:
        h2_agents |= declared_agents(payload, "H2")
    for payload in by_type["H3"]:
        h3_agents |= declared_agents(payload, "H3")

    for name in sorted(h2_agents - h3_agents):
        findings.append("agent '%s' has a specification but no prompt package; "
                        "it cannot ship" % name)
    for name in sorted(h3_agents - h2_agents):
        findings.append("agent '%s' has a prompt package but no specification; "
                        "nothing declares its controls" % name)

    h2_conditions, h3_conditions = {}, {}
    for payload in by_type["H2"]:
        h2_conditions.update(agent_exit_conditions(payload, "H2"))
    for payload in by_type["H3"]:
        h3_conditions.update(agent_exit_conditions(payload, "H3"))

    for name in sorted(set(h2_conditions) & set(h3_conditions)):
        for key in sorted(set(h2_conditions[name]) | set(h3_conditions[name])):
            spec = str(h2_conditions[name].get(key, "")).strip()
            prompt = str(h3_conditions[name].get(key, "")).strip()
            if spec and prompt and spec != prompt:
                findings.append(
                    "agent '%s' exit condition '%s' differs between its "
                    "specification and its prompt: H2 says %r, H3 says %r"
                    % (name, key, spec[:90], prompt[:90]))

    return VerificationResult(
        "CROSS", not findings, findings,
        {"agents_specified": len(h2_agents), "agents_prompted": len(h3_agents)})


#: Contract types deliberately shipped without an acceptance gate, each with the
#: reason. Everything else without a verifier now FAILS rather than passing: an
#: unjudged artifact must block and be looked at, never be promoted because no
#: rule happened to cover it. The note the old branch returned was accurate and
#: useless, because the caller only ever read `result.passed`.
UNGATED_CONTRACTS = {
    "H4_DEFECT_REPORT": "A defect report is evidence produced by a failed audit, "
                        "not work submitted for acceptance. Gating it would ask "
                        "whether a rejection is good enough to be a rejection.",
}

#: Contract types with a deterministic acceptance gate.
VERIFIERS = {
    "H1": verify_h1,
    "H2": verify_h2,
    "H3": verify_h3,
    "H4": verify_h4,
    "H5": verify_h5,
    "H7": verify_h7,
}


def verify(contract_type, payload, repo_root=".", **kwargs):
    """Run the acceptance gate for this contract type.

    An unknown type fails closed. It is the safer direction by a wide margin: a
    false block costs one human look, a false promotion put a rejected
    integration one approval away from being committed.
    """
    verifier = VERIFIERS.get(contract_type)
    if verifier is not None:
        return verifier(payload, repo_root, **kwargs)

    reason = UNGATED_CONTRACTS.get(contract_type)
    if reason is not None:
        return VerificationResult(
            contract_type, True,
            ["%s is ungated by declaration: %s" % (contract_type, reason)])

    return VerificationResult(
        contract_type, False,
        ["no acceptance gate is defined for %s, so it cannot be accepted. Add a "
         "verifier, or declare the type in UNGATED_CONTRACTS with the reason it "
         "needs none." % contract_type])


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Verify a contract payload against the repository's acceptance "
                    "gates: loop_auditor for agent specs, score floors for prompt "
                    "packages, empty deviations for a handoff report.")
    parser.add_argument("payload_file",
                        help="JSON file holding the contract, either a Canonical "
                             "Contract Envelope or a bare payload.")
    parser.add_argument("--contract-type",
                        help="Override the contract type instead of reading it from "
                             "the envelope.")
    parser.add_argument("--repo-root", default=".",
                        help="Repository root used to locate the gate tools.")
    parser.add_argument("--min-score", type=int, default=DEFAULT_AGENT_MIN_SCORE,
                        help="Acceptance score for an agent specification.")
    parser.add_argument("--json", action="store_true",
                        help="Emit the verification result as JSON.")
    args = parser.parse_args(argv)

    with open(args.payload_file, encoding="utf-8") as fh:
        data = json.load(fh)
    contract_type = args.contract_type or data.get("contract_type", "")
    payload = data.get("payload", data)

    kwargs = {"min_score": args.min_score} if contract_type == "H2" else {}
    result = verify(contract_type, payload, args.repo_root, **kwargs)

    if args.json:
        sys.stdout.write(json.dumps(result.as_dict(), indent=2) + "\n")
    else:
        sys.stdout.write("Contract: %s\n" % (contract_type or "(unknown)"))
        for key, value in sorted(result.measurements.items()):
            sys.stdout.write("  %s = %s\n" % (key, value))
        for finding in result.findings:
            sys.stdout.write("  %s\n" % finding)
        sys.stdout.write("RESULT: %s\n" % ("PASS" if result.passed else "FAIL"))
    return 0 if result.passed else 1


if __name__ == "__main__":
    sys.exit(main())
