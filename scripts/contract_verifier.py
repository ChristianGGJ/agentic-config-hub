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
    if any(isinstance(v, dict) for v in scores.values()):
        return [(name, entry) for name, entry in scores.items()
                if isinstance(entry, dict)]
    return [("baseline", scores)]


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
            if not (isinstance(value, str) and value.strip()):
                findings.append(
                    "component '%s' declares no %s; an unassigned component "
                    "cannot be produced and an unjudgeable one cannot be closed"
                    % (label, field))
    return VerificationResult("H1", not findings, findings,
                              {"components": len(components)})


def verify_h4(payload, repo_root, min_score=DEFAULT_AGENT_MIN_SCORE):
    """An audit verdict gates the work it audited, not just its own shape.

    This gate did not exist, and its absence was not neutral: H4 fell through to
    the "no gate defined" branch, which returned *passed*. On the first live run
    the auditor returned FAIL at 80/100 with two HIGH findings, the step was
    recorded SUCCEEDED, and the graph advanced to an irreversible integration
    step whose own success predicate requires the audit to be green.

    A FAIL here is not a malformed artifact - the auditor did its job. What it
    means is that the audited components must go back to their producers, so the
    contract types to reopen travel out in `measurements["remediation_targets"]`.
    """
    verdict = str(payload.get("verdict", "")).upper()
    score = payload.get("score")
    findings_in = payload.get("findings") or []

    blocking = [f for f in findings_in
                if isinstance(f, dict)
                and str(f.get("severity", "")).upper() in ("CRITICAL", "HIGH")]

    findings = []
    if verdict != "PASS":
        findings.append("audit verdict is %s; the audited components are not "
                        "cleared for integration" % (verdict or "missing"))
    if isinstance(score, (int, float)):
        if score < min_score:
            findings.append("audit score %s is below the %d acceptance floor"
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
            str(finding.get("severity", "")).upper(),
            finding.get("component", "unspecified component"),
            str(finding.get("description", ""))[:200]))

    measurements = {"verdict": verdict, "blocking_findings": len(blocking)}
    if isinstance(score, (int, float)):
        measurements["score"] = score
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
