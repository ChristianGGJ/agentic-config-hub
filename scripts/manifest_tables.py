#!/usr/bin/env python3
"""The inventory and the iteration ledger, rendered from data, never restated.

Why it exists. On the full live run the architect restated the approved
inventory in MANIFEST.md by hand, and the restatement was wrong in three ways
at once:

- seven criteria per component became two ("loop_auditor >= 90; six canonical
  exit conditions present");
- C2's owner became a role the inventory had not assigned;
- the engagement's 8 and 8 tool calls, with a 4-call reserve, became 12 and 8
  "per pull request" (DEV-7, DEV-8).

A restatement is where drift enters. Every fact in those two tables already
lives in the run ledger, so the engine renders them, and nothing needs
restating at all.

The section sits between markers, so it can be regenerated in place without
touching the prose around it, which remains the architect's.

Python 3.8+ standard library only. No I/O.
"""

import re

BEGIN = ("<!-- BEGIN GENERATED: inventory and iteration ledger. Rendered by the "
         "engine from the run ledger; anything edited between these markers is "
         "overwritten. -->")
END = "<!-- END GENERATED -->"

_TARGET_AGENT = re.compile(
    r"^agents/(?:tools/)?([A-Za-z0-9][A-Za-z0-9._-]*?)(?:\.tools\.json|\.md)$")


def agent_of(component):
    """The agent a component is: its `agent_name`, or the one its criteria target."""
    name = component.get("agent_name")
    if isinstance(name, str) and name.strip():
        return name.strip()
    for criterion in component.get("acceptance_criteria") or []:
        if isinstance(criterion, dict):
            match = _TARGET_AGENT.match(str(criterion.get("target", "")))
            if match:
                return match.group(1)
    return None


def _cell(value):
    text = "" if value is None else str(value)
    return re.sub(r"\s+", " ", text).replace("|", "\\|").strip()


def _table(headers, rows):
    lines = ["| %s |" % " | ".join(headers),
             "|%s|" % "|".join("---" for _ in headers)]
    for row in rows:
        lines.append("| %s |" % " | ".join(_cell(value) for value in row))
    return "\n".join(lines)


def render_section(inventory, ledger_rows, provenance=""):
    """The generated section: the inventory as approved, then the ledger.

    `ledger_rows` are dicts with id, owner, state, cycles, score, criteria and
    verdict, computed by the engine from the ledger.
    """
    inventory = inventory or {}
    components = [c for c in inventory.get("components") or [] if isinstance(c, dict)]
    inventory_rows = []
    for index, component in enumerate(components, 1):
        criteria = [str(k.get("id")) for k in component.get("acceptance_criteria") or []
                    if isinstance(k, dict)]
        inventory_rows.append([
            component.get("id") or "#%d" % index, component.get("type"),
            agent_of(component) or "", component.get("assigned_role"),
            ", ".join(criteria) or "(none)", component.get("budget_share", "")])
    engagement = [str(k.get("id"))
                  for k in inventory.get("engagement_acceptance_criteria") or []
                  if isinstance(k, dict)]

    parts = [BEGIN, "", "## H1 - Component Inventory (as approved)", ""]
    if provenance:
        parts += [provenance, ""]
    parts.append(_table(["id", "type", "agent", "owner", "acceptance criteria",
                         "budget share"], inventory_rows))
    parts += ["",
              "Engagement criteria: %s" % (", ".join(engagement) or "(none)"),
              "Engagement budget: %s %s, metered across every run of the engagement."
              % (inventory.get("budget_total", "?"), inventory.get("budget_unit", "?")),
              "",
              "## Shared Iteration Ledger",
              "",
              _table(["id", "owner", "state", "audit cycles used", "current score",
                      "criteria", "last verdict"],
                     [[r.get("id"), r.get("owner"), r.get("state"), r.get("cycles"),
                       r.get("score"), r.get("criteria"), r.get("verdict")]
                      for r in ledger_rows or []]),
              "",
              END]
    return "\n".join(parts)


def merge(existing, section):
    """`existing` with the generated section replaced, or appended if absent.

    Everything outside the markers is kept byte for byte, because it is the
    architect's. A BEGIN marker left without its END is dropped rather than
    matched: replacing from it to the end of the file would delete prose.
    """
    text = existing or ""
    start = text.find(BEGIN)
    if start != -1:
        end = text.find(END, start)
        if end != -1:
            return text[:start] + section + text[end + len(END):]
        text = text.replace(BEGIN, "")
    if not text:
        return section + "\n"
    separator = "\n" if text.endswith("\n") else "\n\n"
    if text.endswith("\n\n"):
        separator = ""
    return text + separator + section + "\n"
