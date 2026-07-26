#!/usr/bin/env python3
"""Scope coverage checker: find the concern domains an idea brief forgot.

A user's idea says what the game IS. It almost never says what the project NEEDS:
input remapping, save migration, accessibility, build pipeline, localization,
scope exclusions. This tool checks a brief (or a plan) against a domain profile for
a 2D Godot project and reports the gaps BEFORE the plan is approved. Deterministic,
standard-library only, no network and no LLM calls. ASCII-only output.

It also applies conditional prerequisites: mentioning a leaderboard implies data
handling; mentioning multiplayer implies determinism and latency; mentioning saves
implies a migration story. Those implications are where projects discover work at
the worst moment, so they are checked explicitly.

Rules (id -> what it flags -> severity):

  C1  Required domain with no mention anywhere in the input.            ERROR
  C2  Conditional prerequisite missing: a trigger term appears in scope and the
      domain it implies is absent.                                      ERROR
  C3  Optional domain absent (informational, not a defect).             INFO
  C4  Thin coverage: exactly one weak mention of a required domain.      WARN
  C5  A trigger term appears ONLY inside declared exclusions, so its implied
      work is a decision rather than a gap.                             INFO

Exclusion awareness: a term mentioned in order to exclude it ("out of scope",
"excluded", "not included", "deferred", under a heading like "Out of scope") does
not trigger its prerequisites. That is the difference between forgetting a domain
and deciding against it, and the report states which one it saw.

Input: one or more text/markdown files, or --text "...". A PLAN.md counts as input,
so a plan can be checked as well as a brief.

Exit codes: 0 = PASS, 1 = findings at the fail level, 2 = usage/IO error.
"""

import argparse
import json
import os
import re
import sys

# domain id -> (label, required, why it matters, [keywords])
DOMAINS = [
    ("core_loop", "Core loop and objective", True, "Without a stated loop, every task is speculation.",
     ["core loop", "gameplay loop", "objective", "goal", "win", "lose", "defeat", "progression", "score", "clear a room", "level"]),
    ("input", "Input and controls", True, "Control scheme drives the controller FSM, remapping, and accessibility.",
     ["input", "keyboard", "mouse", "controller", "gamepad", "keybind", "rebind", "remap", "touch"]),
    ("platforms", "Target platforms", True, "Platform scope decides renderer, export presets, and CI matrix.",
     ["windows", "linux", "macos", "web", "html5", "steam", "itch", "platform", "export", "handheld"]),
    ("performance_target", "Performance target", True, "A target tier and frame budget are what make 'snappy' checkable.",
     ["fps", "frame rate", "framerate", "frame budget", "performance", "tier", "60", "30", "stutter", "smooth", "snappy", "old laptop", "low-end"]),
    ("art_pipeline", "Art and asset pipeline", True, "Atlases, import settings, and animation shape both look and draw calls.",
     ["sprite", "pixel art", "art", "atlas", "texture", "animation", "tileset", "asset", "spritesheet"]),
    ("audio", "Audio", True, "Audio is a system (buses, volume, one-shots), not a late asset drop.",
     ["audio", "sound", "sfx", "music", "mixer", "volume", "voice"]),
    ("save_persistence", "Save and persistence", True, "Save decisions are the hardest to change later.",
     ["save", "load", "slot", "checkpoint", "persist", "progress"]),
    ("ui_ux", "UI and UX flow", True, "Menus, pause, settings and onboarding are real work with real scope.",
     ["ui", "hud", "menu", "pause", "settings", "onboarding", "tutorial", "screen"]),
    ("accessibility", "Accessibility", True, "Remapping, colour independence, and effect reduction are cheap early and expensive late.",
     ["accessib", "colorblind", "colourblind", "subtitle", "caption", "screen shake", "reduce motion", "font size", "difficulty option"]),
    ("testing", "Testing strategy", True, "What is tested, and how it runs headless, decides whether changes stay safe.",
     ["test", "gut", "unit test", "regression", "qa", "coverage"]),
    ("build_ci", "Build and CI", True, "A repeatable build is what turns 'it works here' into a deliverable.",
     ["ci", "build", "pipeline", "artifact", "github actions", "release", "version"]),
    ("scope_boundary", "Declared exclusions", True, "What is explicitly OUT is what protects the plan from creep.",
     ["out of scope", "not included", "excluded", "later", "not now", "cut", "post-launch", "future"]),
    ("localization", "Localization", False, "Text baked into scenes is expensive to extract later.",
     ["localis", "localiz", "language", "translat", "i18n", "locale"]),
    ("monetization", "Monetization", False, "Free, paid, or in-app changes storefront, legal, and telemetry work.",
     ["price", "paid", "free", "monetiz", "purchase", "iap", "dlc", "store page"]),
    ("multiplayer", "Multiplayer", False, "Networking is a project, not a feature.",
     ["multiplayer", "co-op", "coop", "versus", "online", "netcode", "peer"]),
    ("analytics", "Analytics and telemetry", False, "Event collection has privacy and consent consequences.",
     ["analytic", "telemetry", "metrics", "event tracking"]),
]

# trigger regex -> (implied domain id, label, keywords that satisfy it)
CONDITIONALS = [
    (r"\b(leaderboard|online|cloud|server|account|login)\b", "data_handling", "Data handling and privacy",
     ["privacy", "gdpr", "consent", "encryption", "terms", "data retention", "personal data"]),
    (r"\b(multiplayer|co-?op|versus|netcode|peer)\b", "netcode_determinism", "Netcode determinism and latency",
     ["determinis", "rollback", "lockstep", "latency", "prediction", "sync", "authoritative"]),
    (r"\b(save|checkpoint|progress)\b", "save_migration", "Save migration story",
     ["migration", "schema version", "versioning", "backward compat", "upgrade path"]),
    (r"\b(purchase|iap|dlc|monetiz|store page|price)\b", "legal_compliance", "Legal and storefront compliance",
     ["refund", "tax", "age rating", "esrb", "pegi", "terms of service", "eula"]),
    (r"\b(user[- ]generated|mod support|share your|workshop)\b", "moderation", "Moderation of user content",
     ["moderation", "report", "filter", "block list", "review queue"]),
    (r"\b(kids?|child(ren)?|family|teen)\b", "age_rating", "Age rating and child-safety rules",
     ["age rating", "coppa", "esrb", "pegi", "parental"]),
    (r"\b(controller|gamepad)\b", "input_remap", "Input remapping and deadzones",
     ["remap", "rebind", "deadzone", "input map", "keybind"]),
]

FIX = {
    "C1": "Ask the human, or record an explicit assumption in the plan. Do not invent the answer.",
    "C2": "The trigger term implies this work: add tasks for it, or state explicitly that it is out of scope.",
    "C3": "Optional: confirm it is genuinely not needed, and say so under declared exclusions.",
    "C4": "One passing mention is not a decision. State the target, the policy, or the owner.",
    "C5": "Nothing to do - the exclusion is recorded. Re-check if the feature comes back into scope.",
}

RE_EXCLUSION_HEADING = re.compile(r"^\s{0,3}#{1,6}\s.*\b(out of scope|exclusion|excluded|not included|non-?goals?)\b", re.IGNORECASE)
RE_EXCLUSION_LINE = re.compile(r"\b(out of scope|excluded|not included|deferred|no longer|will not|won't|post-launch|later)\b", re.IGNORECASE)
RE_HEADING = re.compile(r"^\s{0,3}#{1,6}\s")


def exclusion_lines(text):
    """Return the set of 0-based line indices that sit in an exclusion context."""
    excluded = set()
    in_exclusion_section = False
    for i, line in enumerate(text.splitlines()):
        if RE_HEADING.match(line):
            in_exclusion_section = bool(RE_EXCLUSION_HEADING.match(line))
        if in_exclusion_section or RE_EXCLUSION_LINE.search(line):
            excluded.add(i)
    return excluded


def line_index_of(text, offset):
    return text.count("\n", 0, offset)


def count_hits(text, keywords):
    hits = []
    for kw in keywords:
        pattern = r"\b" + re.escape(kw).replace(r"\ ", r"\s+") + r"\w*"
        found = re.findall(pattern, text, re.IGNORECASE)
        if found:
            hits.append((kw, len(found)))
    return hits


def check(text, lenient):
    findings = []
    coverage = []
    lower = text.lower()

    for domain_id, label, required, why, keywords in DOMAINS:
        hits = count_hits(lower, keywords)
        total = sum(n for _kw, n in hits)
        status = "COVERED" if hits else "MISSING"
        coverage.append(
            {
                "domain": domain_id,
                "label": label,
                "required": required,
                "status": status,
                "mentions": total,
                "evidence": [kw for kw, _n in hits][:4],
                "why": why,
            }
        )
        if not hits:
            if required:
                findings.append(
                    {
                        "rule": "C1",
                        "severity": "WARN" if lenient else "ERROR",
                        "where": domain_id,
                        "detail": "required domain '%s' is never mentioned" % label,
                        "why": why,
                        "fix": FIX["C1"],
                    }
                )
            else:
                findings.append(
                    {
                        "rule": "C3",
                        "severity": "INFO",
                        "where": domain_id,
                        "detail": "optional domain '%s' is absent" % label,
                        "why": why,
                        "fix": FIX["C3"],
                    }
                )
        elif required and total == 1:
            findings.append(
                {
                    "rule": "C4",
                    "severity": "WARN",
                    "where": domain_id,
                    "detail": "thin coverage of '%s': a single mention (%s)" % (label, hits[0][0]),
                    "why": why,
                    "fix": FIX["C4"],
                }
            )

    excluded_line_idx = exclusion_lines(text)
    conditionals = []
    for trigger, domain_id, label, keywords in CONDITIONALS:
        matches = list(re.finditer(trigger, text, re.IGNORECASE))
        if not matches:
            continue
        in_scope = [m for m in matches if line_index_of(text, m.start()) not in excluded_line_idx]
        hits = count_hits(lower, keywords)
        if hits:
            status = "COVERED"
        elif not in_scope:
            status = "EXCLUDED"
        else:
            status = "MISSING"
        conditionals.append(
            {
                "domain": domain_id,
                "label": label,
                "trigger": matches[0].group(0),
                "mentions_in_scope": len(in_scope),
                "status": status,
                "evidence": [kw for kw, _n in hits][:4],
            }
        )
        if status == "MISSING":
            findings.append(
                {
                    "rule": "C2",
                    "severity": "ERROR",
                    "where": domain_id,
                    "detail": "'%s' appears in scope, which implies '%s' - and that is absent" % (in_scope[0].group(0), label),
                    "why": "Implied work discovered late is the most expensive kind.",
                    "fix": FIX["C2"],
                }
            )
        elif status == "EXCLUDED":
            findings.append(
                {
                    "rule": "C5",
                    "severity": "INFO",
                    "where": domain_id,
                    "detail": "'%s' appears only inside declared exclusions: '%s' is a decision, not a gap" % (matches[0].group(0), label),
                    "why": "A declared exclusion is a decision; only an undeclared one is a defect.",
                    "fix": FIX["C5"],
                }
            )

    return findings, coverage, conditionals


def print_report(report):
    print("=" * 78)
    print("SCOPE COVERAGE CHECKER")
    print("=" * 78)
    print("Input     : %s" % report["input"])
    print("Words     : %d" % report["word_count"])
    c = report["counts"]
    print("Findings  : %d ERROR / %d WARN / %d INFO" % (c["error"], c["warn"], c["info"]))
    print("")
    print("%-22s %-9s %-9s %8s  %s" % ("domain", "required", "status", "mentions", "evidence"))
    print("-" * 78)
    for row in report["coverage"]:
        print(
            "%-22s %-9s %-9s %8d  %s"
            % (
                row["domain"][:22],
                "yes" if row["required"] else "no",
                row["status"],
                row["mentions"],
                ", ".join(row["evidence"])[:26],
            )
        )
    print("")
    if report["conditionals"]:
        print("Conditional prerequisites (triggered by the input)")
        print("-" * 78)
        for row in report["conditionals"]:
            print("  %-24s %-9s trigger: %-14s %s" % (row["domain"][:24], row["status"], row["trigger"], ", ".join(row["evidence"])[:20]))
        print("")
    for sev in ("ERROR", "WARN", "INFO"):
        group = [f for f in report["findings"] if f["severity"] == sev]
        if not group:
            continue
        print("-" * 78)
        print("%s (%d)" % (sev, len(group)))
        print("-" * 78)
        for f in group:
            print("[%s] %s" % (f["rule"], f["where"]))
            print("      %s" % f["detail"])
            print("      why : %s" % f["why"])
            print("      fix : %s" % f["fix"])
        print("")
    print("=" * 78)
    print("VERDICT: %s" % report["verdict"])
    print("=" * 78)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Check an idea brief or plan for omitted concern domains and implied prerequisites (rules C1-C4).",
        epilog='Example: scope_coverage_checker.py brief.md PLAN.md --json',
    )
    parser.add_argument("inputs", nargs="*", help="Text/markdown files to check (brief, plan, notes).")
    parser.add_argument("--text", help="Inline text to check instead of files.")
    parser.add_argument("--lenient", action="store_true", help="Report missing required domains as WARN instead of ERROR.")
    parser.add_argument(
        "--fail-on",
        choices=("error", "any", "never"),
        default="error",
        help="Exit 1 when findings reach this level (default: error).",
    )
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON instead of the text report.")
    args = parser.parse_args(argv)

    if not args.inputs and not args.text:
        sys.stderr.write("error: provide at least one input file, or --text\n")
        return 2

    chunks = []
    names = []
    if args.text:
        chunks.append(args.text)
        names.append("<inline text>")
    for path in args.inputs:
        if not os.path.isfile(path):
            sys.stderr.write("error: input not found: %s\n" % path)
            return 2
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as fh:
                chunks.append(fh.read())
        except IOError as exc:
            sys.stderr.write("error: cannot read %s (%s)\n" % (path, exc))
            return 2
        names.append(path.replace("\\", "/"))

    text = "\n".join(chunks)
    findings, coverage, conditionals = check(text, args.lenient)
    errors = [f for f in findings if f["severity"] == "ERROR"]
    warns = [f for f in findings if f["severity"] == "WARN"]
    infos = [f for f in findings if f["severity"] == "INFO"]

    if args.fail_on == "never":
        verdict = "PASS"
    elif args.fail_on == "any":
        verdict = "FAIL" if (errors or warns) else "PASS"
    else:
        verdict = "FAIL" if errors else "PASS"

    order = {"ERROR": 0, "WARN": 1, "INFO": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["rule"], f["where"]))
    report = {
        "tool": "scope_coverage_checker",
        "version": "1.0.0",
        "input": ", ".join(names),
        "word_count": len(re.findall(r"\w+", text)),
        "coverage": coverage,
        "conditionals": conditionals,
        "counts": {"error": len(errors), "warn": len(warns), "info": len(infos), "total": len(findings)},
        "verdict": verdict,
        "fail_on": args.fail_on,
        "findings": findings,
    }

    if args.json:
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print_report(report)
    return 1 if verdict == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
