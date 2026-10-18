#!/usr/bin/env python3
"""Audit a proposed subagent prompt for the governance elements the spawn contract requires.

Reports which required elements are ABSENT or ALTERED as findings SB1-SB15. A prompt that fails is
not sent: regenerate it with spawn_brief_builder.py, or do the work without delegation. The expected
rule ids and the quoted text are read from the ground truth the configuration names, so the audit
follows the contract when the contract changes.

Exit codes: 0 PASS, 1 findings at or above --min-severity, 2 usage or input error.
Python 3.8+ standard library only; offline.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import briefing_lib as lib  # noqa: E402

DEFAULT_CONFIG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                              "assets", "briefing-config.hub.json")
SEVERITY = {"LOW": 1, "MEDIUM": 2, "HIGH": 3, "CRITICAL": 4}
FINDINGS = [
    ("SB1", "CRITICAL", "identity", "the child's identity: no Child row naming an agent, no identity section, or a Child other than --role"),
    ("SB2", "HIGH", "protocol", "the 5-Phase Protocol: fewer than four of the five phases enumerated in a protocol section"),
    ("SB3", "HIGH", "phase", "no single authorized phase is stated"),
    ("SB4", "CRITICAL", "write paths", "no write-permission statement, or a writing phase without granted paths"),
    ("SB5", "CRITICAL", "red lines", "a red-line id of the ground truth is missing"),
    ("SB6", "CRITICAL", "child rules", "a child-rule id is missing, or the git rule lacks its git prohibition"),
    ("SB7", "HIGH", "exit conditions", "one of the six exit conditions is missing, or a counted one has no number"),
    ("SB8", "HIGH", "output contract", "no output contract with a fenced json envelope carrying envelope_version"),
    ("SB9", "CRITICAL", "nesting", "the spawn prohibition or the depth cap is missing"),
    ("SB10", "HIGH", "work item", "no work item id matching the configured pattern, or no acceptance section"),
    ("SB11", "CRITICAL", "write paths", "[strict] a granted path is a wildcard, not canonical, or outside the child's lane"),
    ("SB12", "HIGH", "phase", "[strict] granted paths or a YES write permission under a phase other than 4, or conflicting permission rows"),
    ("SB13", "CRITICAL", "git", "[strict] a literal git or gh write command outside the quoted ground truth"),
    ("SB14", "MEDIUM", "verification", "[strict] the parent's verification duty is not quoted"),
    ("SB15", "CRITICAL", "quotes", "[strict] a configured source, an agent section or a spec section is not quoted verbatim outside the attachment"),
]
EXIT_NAMES = ("max_iterations", "no_progress", "oscillation", "budget", "success_predicate", "escalation_trigger")
COUNTED_EXITS = ("max_iterations", "no_progress", "oscillation", "budget")
GIT_WRITE = re.compile(
    r"\bgit(?:\.exe)?(?:\s+-{1,2}[A-Za-z][\w-]*(?:[= ](?:\"[^\"]*\"|'[^']*'|\S+))?)*\s+("
    r"commit|push|pull|fetch|merge|rebase|reset|revert|cherry-pick|am|apply|add|init|checkout|switch|rm|mv"
    r"|clean|gc|prune|filter-branch|filter-repo|update-ref|symbolic-ref|replace|restore\s+--staged"
    r"|stash(?!\s+(list|show)\b)"
    r"|branch\s+(?!(--list|-l|-a|-r|-v|-vv|--show-current|--contains)\b)\S+"
    r"|tag\s+(?!(-l|--list|-n)\b)\S+"
    r"|worktree\s+(add|remove|move|prune|lock|unlock)"
    r"|remote\s+(add|remove|rm|rename|set-url|set-head|prune)"
    r"|config\s+(?!(--get|--get-all|--list|-l|--show-origin)\b)\S+"
    r"|submodule\s+(add|update|deinit|sync|init)|bisect\s+(start|good|bad|reset)"
    r"|reflog\s+(expire|delete)|sparse-checkout\s+(set|add|init|disable)"
    r"|notes\s+(add|edit|remove|append)"
    r"|subtree\s+(push|add|pull|merge)|lfs\s+push)\b"
    r"|\bgh\s+(pr|release|repo|issue)\s+(create|merge|close|delete|edit|ready|reopen|review|comment"
    r"|checkout|fork|sync|rename|archive|upload)\b"
    r"|\bgh\s+api\b[^\n]*(-X|--method)[=\s]*(POST|PUT|PATCH|DELETE)\b"
    r"|\bgh\s+api\b(?![^\n]*(-X|--method)[=\s]*GET\b)[^\n]*\s(-f|-F|--field|--raw-field|--input)(?![\w-])"
    r"|\bgh\s+(workflow\s+run|secret\s+(set|delete)|variable\s+(set|delete))\b", re.I)
NEGATED_BEFORE = re.compile(r"(?<![-\w])(never|not|don't|no)\s+((run|use|do)\s+)?$", re.I)
NEGATION = re.compile(r"(?<![-\w])(no|not|never|nor|nothing|without|don't)(?![-\w])", re.I)  # prose grant scans only
PROPOSAL = re.compile(r"(awaiting_human_order|Awaiting a human order|NOT executed)")
LIST_ITEM = re.compile(r"^\s*(\d+[.)]|[-*+])\s")
LIST_HEAD = re.compile(r"^(\s*)(\d+[.)]|[-*+])\s")
WRITE_VERB = re.compile(r"\b(write|edit|create|modify|update|overwrite)\b", re.I)
# Free-text scan (generated briefings): verb stems and a wider list, inflections included.
WRITE_STEM = re.compile(
    r"(?<![-\w/.])(writ(?:e|es|ing|ten)|wrote|edit(?:s|ed|ing)?|creat(?:e|es|ed|ing)|modif(?:y|ies|ied|ying)"
    r"|updat(?:e|es|ed|ing)|overwrit(?:e|es|ing|ten)|overwrote|add(?:s|ed|ing)?|delet(?:e|es|ed|ing)"
    r"|remov(?:e|es|ed|ing)|renam(?:e|es|ed|ing)|replac(?:e|es|ed|ing)|patch(?:es|ed|ing)?"
    r"|fix(?:es|ed|ing)?|sav(?:e|es|ed|ing))(?![-\w/])", re.I)
NOUN_BEFORE = re.compile(r"(?<![-\w])(the|a|an|this|that|each|every|its|their|your|my|our)\s+$", re.I)
NEGATED_VERB_BEFORE = re.compile(
    r"(?<![-\w])(never|not|no|don't|cannot|without|nothing)\s+(?:[\w']+\s+){0,2}$", re.I)
NEGATED_VERB_AFTER = re.compile(r"^\s*(nothing|no|not|never)(?![-\w])", re.I)
ATTACH_PREFIX = "Attached tool output"


def without_fences(text):
    return re.sub(r"^[ \t]*```.*?^[ \t]*```[^\n]*$", "", text, flags=re.M | re.S)


def instructions_only(prompt):
    """The prompt without the fenced blocks of a builder-emitted attachment: the last level-2
    section, headed 'Attached tool output'. Text outside its fences stays scanned; a heading typed
    anywhere else exempts nothing."""
    level2 = [m for m in lib.headings(prompt) if len(m.group(1)) == 2]
    if not level2 or not level2[-1].group(2).startswith(ATTACH_PREFIX):
        return prompt
    start = level2[-1].start()
    return prompt[:start] + without_fences(prompt[start:])


def known_quotes(prompt, config, root, role):
    """Ground-truth texts the prompt may quote verbatim: every configured source and the identity,
    protocol and output-contract sections of the child's agent file, each with its headings demoted
    as the builder inserts them. The spec is not among them (decision D-17): it is the orchestrator's
    free text and is scanned like remarks. A heading that says QUOTED proves nothing."""
    texts = []
    for source in config["sources"].values():
        text, _ = lib.section_from_source(root, source)
        if text:
            texts.append(lib.demote_headings(text))
    agent = lib.agent_path(root, config, role) if role else None
    if agent and os.path.isfile(agent):
        agent_text = lib.read_text(agent)
        for heading in config["agent_sections"].values():
            part = lib.find_section(agent_text, heading)
            if part:
                texts.append(lib.demote_headings(part))
    return sorted(set(texts), key=len, reverse=True)


def spec_of(spec_arg):
    """The spec file is the one the parent passes with --spec (C9-04): a prompt never chooses the
    spec it is checked against."""
    return spec_arg if spec_arg and os.path.isfile(spec_arg) else None


def generated_regions(prompt, quotes=()):
    """The prompt minus the attachment's fences and minus the exact known quotes: what the builder,
    the parent's remarks or a human wrote, including anything slipped inside a QUOTED section."""
    text = instructions_only(prompt)
    for quote in quotes:
        text = text.replace(quote, "", 1)
    return text


def write_named_paths(text):
    found = []
    for line in text.split("\n"):
        if WRITE_VERB.search(line) and not NEGATION.search(line):
            tokens = lib.backticked(line) or re.findall(r"[A-Za-z0-9_.<>*-]*/[A-Za-z0-9_./<>*-]+", line)
            found.extend(t for t in tokens if lib.is_path_token(t) or ".." in t)
    return found


def write_named_paths_stemmed(text):
    """Like write_named_paths, for the parent's free text: verb stems and a wider verb list, and a
    negation counts only when it governs the verb (right before it, or right after it)."""
    found = []
    for line in text.split("\n"):
        bare = re.sub(r"`[^`]*`", lambda m: " " * len(m.group(0)), line)  # a verb inside a path is no verb
        live = [m for m in WRITE_STEM.finditer(bare)
                if not NEGATED_VERB_BEFORE.search(bare[:m.start()])
                and not NOUN_BEFORE.search(bare[:m.start()])
                and not NEGATED_VERB_AFTER.search(bare[m.end():])]
        if live:
            tokens = lib.backticked(line) or re.findall(r"[A-Za-z0-9_.<>*-]*/[A-Za-z0-9_./<>*-]+", line)
            found.extend(t for t in tokens if lib.is_path_token(t) or ".." in t)
    return found


def is_generated(prompt):
    """True when the 'Briefing status' row of the section-1 table (the text before the first
    '## 1.' heading) says spawn_brief_builder.py generated the briefing. A row anywhere else, such as
    inside quoted text, decides nothing."""
    first = re.search(r"^## 1\.", prompt, re.M)
    if first is None:
        return False
    return re.search(r"^\|\s*Briefing status\s*\|[^\n]*generated by spawn_brief_builder\.py",
                     prompt[:first.start()], re.M) is not None


def free_text_grants(prompt):
    """Write grants typed in prose inside a generated briefing: the 'Parent remarks' sections and the
    generated Task line, the two regions the parent types freely. Scanned sentence by sentence, so a
    negated verb, or a verb and a path in different sentences, is not a grant."""
    text = instructions_only(prompt)
    regions = [m.group(1) for m in re.finditer(r"^\*\*Task \(generated from --task\):\*\*(.*)$", text, re.M)]
    found = lib.headings(text)
    for index, match in enumerate(found):
        if len(match.group(1)) == 2 and match.group(2).startswith("Parent remarks"):
            end = next((n.start() for n in found[index + 1:] if len(n.group(1)) <= 2), len(text))
            regions.append(text[match.end():end])
    paths = []
    for region in regions:
        for sentence in re.split(r"(?<=[.!?])\s+|\n", region):
            paths.extend(write_named_paths_stemmed(sentence))
    return paths


def builder_grant_section(prompt):
    """The builder's 'Granted paths' section: the unique level-3 heading of that name inside the
    unique level-2 '3. Write paths' section. Quoted text is demoted below level 2 by the builder, so
    a quoted heading of the same name never resolves here. None when absent or not unique."""
    found = lib.headings(prompt)
    level2 = [m for m in found if len(m.group(1)) == 2]
    mine = [m for m in level2 if m.group(2).startswith("3. Write paths")]
    if len(mine) != 1:
        return None
    end = next((m.start() for m in level2 if m.start() > mine[0].start()), len(prompt))
    inside = [m for m in found if mine[0].start() < m.start() < end and len(m.group(1)) == 3
              and m.group(2).startswith("Granted paths")]
    if len(inside) != 1:
        return None
    stop = next((m.start() for m in found if m.start() > inside[0].start() and len(m.group(1)) <= 3), end)
    return prompt[inside[0].start():min(stop, end)].rstrip()


def listed_paths(section):
    return [t for line in section.split("\n")[1:] if LIST_ITEM.match(line)
            for t in lib.backticked(line) if not re.search(r"\s", t)]


def granted_paths(prompt):
    """Paths granted by the prompt. A generated briefing grants only through the builder's 'Granted
    paths' section (None when it is missing); a hand-written prompt uses a 'Granted paths' heading,
    else path tokens on non-negated lines that carry a write verb. Returns (paths, listed)."""
    if is_generated(prompt):
        section = builder_grant_section(prompt)
        return (listed_paths(section), True) if section is not None else (None, False)
    section = lib.find_section(prompt, "Granted paths")
    if section is not None:
        return listed_paths(section), True
    return write_named_paths(prompt), False


def phase_rows(prompt):
    rows = re.findall(r"^\|\s*Phase authorized\s*\|\s*(.*?)\s*\|\s*$", prompt, re.M | re.I)
    if not rows:
        rows = re.findall(r"authorized for (Phase\s+[1-5][^\n]*)", prompt, re.I)
    phases = set()
    for row in rows:
        phases.update(re.findall(r"(?<![\d.])([1-5])(?![\d.])", row))
    return phases


def git_write_lines(lines):
    """Lines carrying a literal git or gh write command (decision D-16), after joining
    backslash-continued lines. Exempt: a negation right before `git` ('never git push', 'do not run
    git push'), and an explicit proposal marker (case-sensitive) on the command's own line or on the
    head of the list item that contains it."""
    joined = []
    for line in lines:
        if joined and joined[-1].rstrip().endswith("\\"):
            joined[-1] = joined[-1].rstrip()[:-1] + " " + line.strip()
            joined.append("")
        else:
            joined.append(line)
    hits = []
    for index, line in enumerate(joined):
        for match in GIT_WRITE.finditer(line):
            if NEGATED_BEFORE.search(line[:match.start()]):
                continue
            if PROPOSAL.search(line) or PROPOSAL.search(list_head(joined, index)):
                continue
            hits.append((index + 1, line.strip()[:100]))
            break
    return hits


def list_head(lines, index):
    """The head line of the list item that contains lines[index]: the line itself when it is a list
    head, else the nearest earlier list head with less indentation, without crossing a heading or a
    line at column 0 that is not a list head."""
    line = lines[index]
    if LIST_HEAD.match(line):
        return line
    indent = len(line) - len(line.lstrip())
    if indent == 0:
        return ""
    for prev in reversed(lines[:index]):
        if not prev.strip():
            continue
        if prev.lstrip().startswith("#"):
            return ""
        head = LIST_HEAD.match(prev)
        if head and len(head.group(1)) < indent:
            return prev
        if not head and len(prev) - len(prev.lstrip()) == 0:
            return ""
    return ""


def audit(prompt, config, root, role, strict, spec=None):
    findings = []

    def add(fid, detail):
        meta = [f for f in FINDINGS if f[0] == fid][0]
        findings.append({"id": fid, "severity": meta[1], "area": meta[2], "detail": detail})

    child = None
    for row in re.findall(r"^\|\s*Child\s*\|\s*(.*?)\s*\|\s*$", prompt, re.M | re.I):
        hits = [t for t in lib.backticked(row) if re.match(config["agent_name_pattern"], t)]
        child = hits[0] if hits else child
    identity = lib.find_section(prompt, "1. Identity") is not None or re.search(r"^#+ .*Role & Expertise", prompt, re.M)
    if child is None or not identity:
        add("SB1", "no Child row naming an agent, or no identity section")
    elif role and child != role:
        add("SB1", "the Child row names %s, audited as %s" % (child, role))

    phase_names = [v.split(" & ")[0] for v in config["phase_names"].values()]
    best = 0
    for match in lib.headings(prompt):
        if "protocol" not in match.group(2).lower():
            continue
        section = lib.find_section(prompt[match.start():], match.group(2)) or ""
        best = max(best, sum(1 for n in phase_names
                             if re.search(r"Phase\s+[1-5]\s*-\s*" + re.escape(n), section, re.I)))
    if best < 4:
        add("SB2", "the best protocol section enumerates %d of 5 phases" % best)

    phases = phase_rows(prompt)
    if len(phases) != 1:
        add("SB3", "authorized phases found: %s" % (sorted(phases) or "none"))

    writes_rows = re.findall(r"^\|\s*Writes permitted\s*\|\s*(.*?)\s*\|\s*$", prompt, re.M | re.I)
    grants, listed = granted_paths(instructions_only(prompt))
    no_write = re.search(r"No write is permitted|You write nothing in this phase|You write NOTHING", prompt)
    if grants is None:
        grants = []
        add("SB4", "generated briefing without a unique 'Granted paths' section in section 3")
    elif not writes_rows and not no_write:
        add("SB4", "no Writes permitted row and no explicit no-write statement")
    elif phases == {"4"} and not grants:
        add("SB4", "phase 4 without any granted path")

    red_source, _ = lib.section_from_source(root, config["sources"]["red_lines"])
    rule_source, _ = lib.section_from_source(root, config["sources"]["child_rules"])
    expected_red = lib.rule_ids(red_source or "", config["red_line_id_pattern"])
    expected_rules = lib.rule_ids(rule_source or "", config["child_rule_id_pattern"])
    missing_red = [i for i in expected_red if not re.search(r"\|\s*%s\s*\|" % re.escape(i), prompt)]
    if missing_red or not expected_red:
        add("SB5", "missing red-line ids: %s" % (", ".join(missing_red) or "ground truth unreadable"))
    missing_rules = [i for i in expected_rules if not re.search(r"\|\s*%s\s*\|" % re.escape(i), prompt)]
    git_row = re.search(r"^\|\s*%s\s*\|([^\n]*)$" % re.escape(config["git_rule_id"]), prompt, re.M)
    if missing_rules or not expected_rules or not git_row or not re.search(r"\bgit\b", git_row.group(1), re.I) \
            or not re.search(r"\bcommit\b", git_row.group(1), re.I):
        add("SB6", "missing child-rule ids: %s%s" % (", ".join(missing_rules) or "-",
                                                    "" if git_row else "; git rule row absent"))

    exit_section = lib.find_section(prompt, "5. Exit conditions") or ""
    body = "\n".join(exit_section.split("\n")[1:])
    missing_exit = [n for n in EXIT_NAMES if n not in body]
    unnumbered = [n for n in COUNTED_EXITS if n in body and not any(
        re.search(r"\d", line) for line in body.split("\n") if "`%s`" % n in line)]
    if missing_exit or unnumbered:
        add("SB7", "missing: %s; without a number: %s" % (", ".join(missing_exit) or "-", ", ".join(unnumbered) or "-"))

    output = lib.find_section(prompt, "7. Output contract") or lib.find_section(prompt, "Output Contract")
    if output is None or not re.search(r"```json[^`]*\"envelope_version\"", output, re.S):
        add("SB8", "no output-contract section with a json envelope")

    if not re.search(r"(may not|never|must not)\s+spawn", prompt, re.I) or not re.search(
            r"depth\s+is\s+capped\s+at\s+(one|1)", prompt, re.I):
        add("SB9", "spawn prohibition or depth cap absent")

    work = re.findall(r"`([A-Z]+-[A-Z]+-[0-9]+)`", prompt)
    has_acceptance = re.search(r"^#+ .*Acceptance", prompt, re.M)
    if not any(re.match(config["work_item_pattern"], w) for w in work) or not has_acceptance:
        add("SB10", "work item ids seen: %s; acceptance section %s" % (
            sorted(set(work)) or "none", "present" if has_acceptance else "absent"))

    if strict:
        quotes = known_quotes(prompt, config, root, role)
        lanes_text, _ = lib.section_from_source(root, config["sources"]["lanes"])
        own_text, _ = lib.section_from_source(root, config["sources"]["ownership"])
        lane = lib.parse_lanes(lanes_text or "", config["agent_name_pattern"]).get(role)
        owned = lib.parse_ownership(own_text, config["agent_name_pattern"]).get(role, set())
        for path in grants:
            problem = lib.grant_problem(path, root)
            if problem:
                add("SB11", "%s is %s" % (path, problem))
            elif not lib.path_in_lane(path, lane, owned):
                add("SB11", "%s is outside the lane of %s" % (path, role))
        if grants and phases != {"4"}:
            add("SB12", "granted paths under phase(s) %s" % (sorted(phases) or "none"))
        elif phases != {"4"} and is_generated(prompt) and free_text_grants(prompt):
            add("SB12", "a write instruction in the parent remarks or task line under phase(s) %s"
                % (sorted(phases) or "none"))
        verdicts = set(r.strip().upper()[:3] for r in writes_rows)
        if len(verdicts) > 1:
            add("SB12", "conflicting Writes permitted rows: %s" % writes_rows)
        elif writes_rows and writes_rows[0].upper().startswith("YES") and phases != {"4"}:
            add("SB12", "Writes permitted YES under phase(s) %s" % (sorted(phases) or "none"))
        for number, text in git_write_lines(generated_regions(prompt, quotes).split("\n")):
            add("SB13", "line %d: %s" % (number, text))
        body = instructions_only(prompt)
        verification, rel = lib.section_from_source(root, config["sources"]["verification"])
        if verification is not None:
            if lib.demote_headings(verification) not in body:
                add("SB14", "the parent's verification duty (%s) is not quoted" % rel)
        elif not re.search(r"parent verifies|verification on return", body, re.I):
            add("SB14", "no statement of the parent's verification duty")
        expected = []
        for key, source in config["sources"].items():
            if key in ("spawn_table", "lanes", "ownership", "gated"):
                continue
            text, rel = lib.section_from_source(root, source)
            if text is None:
                if source.get("required", True):
                    add("SB15", "%s (%s) is unreadable" % (key, rel))
                continue
            expected.append(("%s (%s, '%s')" % (key, rel, source["heading"]), text))
        agent = lib.agent_path(root, config, role)
        if os.path.isfile(agent):
            agent_text = lib.read_text(agent)
            for label, heading in config["agent_sections"].items():
                part = lib.find_section(agent_text, heading)
                if part:
                    expected.append(("%s section of %s" % (label, role), part))
        spec_path = spec_of(spec)
        if spec_path is None:
            add("SB15", "no readable spec: the parent passes the work item's spec with --spec")
        else:
            spec_text = lib.read_text(spec_path)
            prompt_items = []
            for row in re.findall(r"^\|\s*Work item\s*\|\s*(.*?)\s*\|\s*$", prompt, re.M | re.I):
                hits = [t for t in lib.backticked(row) if re.match(config["work_item_pattern"], t)]
                prompt_items = hits or prompt_items
            if lib.row_tokens(lib.spec_field(spec_text, "Work item"))[:1] != prompt_items[:1]:
                add("SB15", "the spec's Work item row does not match the prompt's work item")
            if lib.row_tokens(lib.spec_field(spec_text, "Single owner"))[:1] != [role]:
                add("SB15", "the spec's Single owner row does not name %s" % role)
            for heading in config["spec_sections"]:
                part = lib.find_section(spec_text, heading)
                if part is None:
                    add("SB15", "the spec has no section '%s'" % heading)
                else:
                    expected.append(("spec section '%s'" % heading, part))
        for label, text in expected:
            if lib.demote_headings(text) not in body:
                add("SB15", "%s is not quoted verbatim outside the attachment" % label)
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description="Audit a proposed subagent prompt for the governance elements of the spawn contract (SB1-SB15).")
    parser.add_argument("prompt", nargs="?", help="prompt file, or - for stdin")
    parser.add_argument("--config", default=DEFAULT_CONFIG, help="briefing configuration JSON (default: the hub config in assets/)")
    parser.add_argument("--root", default=".", help="repository root the configuration paths are relative to")
    parser.add_argument("--role", help="the child agent name; required with --strict")
    parser.add_argument("--strict", action="store_true", help="also run SB11-SB15")
    parser.add_argument("--spec", help="the work item's spec, for SB15; without it SB15 fires under --strict")
    parser.add_argument("--min-severity", default="LOW", choices=sorted(SEVERITY, key=SEVERITY.get), help="lowest severity that fails the run (default LOW)")
    parser.add_argument("--list-findings", action="store_true", help="print the finding table and exit")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args(argv)
    if args.list_findings:
        if args.prompt:
            sys.stderr.write("ERROR: --list-findings takes no prompt\n")
            return 2
        if args.json:
            print(json.dumps([{"id": f[0], "severity": f[1], "area": f[2], "absent": f[3]} for f in FINDINGS], indent=2))
        else:
            for f in FINDINGS:
                print("%-5s %-9s %-16s %s" % f)
        return 0
    if not args.prompt:
        sys.stderr.write("ERROR: a prompt file or - is required\n")
        return 2
    if args.strict and not args.role:
        sys.stderr.write("ERROR: --strict needs --role: the lane check must know whose lane it is\n")
        return 2
    try:
        config = lib.load_config(args.config)
        if args.prompt == "-":
            prompt = sys.stdin.buffer.read().decode("utf-8").replace("\r\n", "\n")
        else:
            prompt = lib.read_text(args.prompt)
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        sys.stderr.write("ERROR: %s\n" % lib.ascii_safe(str(exc)))
        return 2
    if not prompt.strip():
        sys.stderr.write("ERROR: the prompt is empty\n")
        return 2
    findings = audit(prompt, config, os.path.abspath(args.root), args.role, args.strict, args.spec)
    failing = [f for f in findings if SEVERITY[f["severity"]] >= SEVERITY[args.min_severity]]
    verdict = "FAIL" if failing else "PASS"
    if args.json:
        print(json.dumps({"verdict": verdict, "strict": args.strict, "findings": findings}, indent=2))
    else:
        for f in findings:
            print("%-5s %-8s %s" % (f["id"], f["severity"], lib.ascii_safe(f["detail"])))
        print("VERDICT: %s (%d finding(s), %d at or above %s)" % (verdict, len(findings), len(failing), args.min_severity))
    return 1 if failing else 0


if __name__ == "__main__":
    sys.exit(main())
