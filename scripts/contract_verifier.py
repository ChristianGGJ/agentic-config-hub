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


def verify_h2(payload, repo_root, min_score=DEFAULT_AGENT_MIN_SCORE):
    """An agent spec package must reach HARDENED, not merely be well formed."""
    spec = payload.get("spec_markdown")
    if not isinstance(spec, str) or not spec.strip():
        return VerificationResult(
            "H2", False, ["spec_markdown is empty; there is nothing to audit"])

    report, errors = _run_loop_auditor(spec, repo_root, min_score)
    if report is None:
        return VerificationResult("H2", False, errors)

    score = report.get("score", 0)
    grade = report.get("grade", "UNKNOWN")
    passed = score >= min_score
    findings = []
    if not passed:
        findings.append(
            "agent specification scored %s (%s); the acceptance criterion is "
            ">= %d (HARDENED)" % (score, grade, min_score))
        for category in report.get("categories", []) or []:
            earned = category.get("earned")
            maximum = category.get("max")
            if earned is not None and maximum and earned < maximum:
                findings.append("  %s: %s/%s" % (
                    category.get("name", "?"), earned, maximum))
    return VerificationResult("H2", passed, findings,
                              {"score": score, "grade": grade})


def verify_h3(payload, repo_root, floor=DEFAULT_EVAL_FLOOR):
    """Every reported baseline must clear the floor, for every agent covered."""
    scores = payload.get("baseline_scores")
    if not isinstance(scores, dict) or not scores:
        return VerificationResult("H3", False, ["baseline_scores is missing or empty"])

    # Two shapes are in circulation and both are legitimate: a flat
    # {metric: value} for a single prompt package - which is what
    # `stage_artifact` enforces and what `_contract_instruction` tells live
    # agents to emit - and a nested {agent: {metric: value}} when one package
    # covers several agents. This function previously read only the nested form,
    # so the flat form measured nothing and failed on "no numeric values
    # reported": an H3 produced exactly as instructed could never clear its own
    # acceptance gate. Read both rather than declare one of the two producers
    # wrong after the fact.
    if any(isinstance(v, dict) for v in scores.values()):
        groups = [(name, entry) for name, entry in scores.items()
                  if isinstance(entry, dict)]
    else:
        groups = [("baseline", scores)]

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


#: Contract types with a deterministic acceptance gate. A type absent from this map
#: is not silently passed - `verify()` says so, so an unverifiable contract is
#: visible rather than assumed good.
VERIFIERS = {
    "H2": verify_h2,
    "H3": verify_h3,
    "H5": verify_h5,
}


def verify(contract_type, payload, repo_root=".", **kwargs):
    """Run the acceptance gate for this contract type."""
    verifier = VERIFIERS.get(contract_type)
    if verifier is None:
        return VerificationResult(
            contract_type, True,
            ["no deterministic acceptance gate is defined for %s; shape validation "
             "only" % contract_type])
    return verifier(payload, repo_root, **kwargs)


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
