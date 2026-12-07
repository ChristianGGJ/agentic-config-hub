---
title: "Subagent Briefing - Core Agentic Design & Loop Safety"
description: "Use when an orchestrator is about to delegate a work item to a subagent: generate the mandatory briefing by quoting the repository's ground truth. Agent skill for Claude Code, Codex CLI, Gemini CLI, OpenClaw."
---

# Subagent Briefing

<div class="page-meta" markdown>
<span class="meta-badge">:material-robot: Core Agentic Design</span>
<span class="meta-badge">:material-identifier: `subagent-briefing`</span>
<span class="meta-badge">:material-github: <a href="https://github.com/ChristianGGJ/agentic-config-hub/tree/main/skills/subagent-briefing/SKILL.md">Source</a></span>
</div>

<div class="install-banner" markdown>
<span class="install-label">Install:</span> <code>claude /plugin install core-agentic-design</code>
</div>


## Purpose

A child agent inherits nothing. Governance that lives in files reaches a subagent only when its
prompt carries it, and a hand-written prompt carries whatever its author remembered that day. An
unbriefed child writes during discovery, writes outside its lane, commits, loops, or edits the
ground truth to make its own change pass - each a competent agent missing one file.

This skill closes that hole with three deterministic tools, configured by one JSON file that says
where the ground truth lives:

| Tool | Does |
|---|---|
| `scripts/spawn_brief_builder.py` | Generates the briefing for one (parent, child, work item, phase) by quoting the configured sources, and refuses a spawn the ground truth does not allow |
| `scripts/spawn_prompt_auditor.py` | Reports which governance elements a proposed prompt lacks or alters, as findings SB1-SB15; a prompt that fails is not sent |
| `scripts/handoff_envelope_validator.py` | Checks the child's return envelope: shape and consistency rules ENV001-ENV010, checksums under `--root` (default `.`), and identity and phase bound to what the parent briefed |

All three are Python 3.8+ standard library only, offline, deterministic, with `--help` and `--json`
and ASCII-only console output. They share `scripts/briefing_lib.py` (Markdown sections, lanes,
ownership, path globs), which never writes, never calls a network and never runs a subprocess.

## Configuration

`assets/briefing-config.hub.json` describes this repository's layout: the agents folder and the
section names of an agent file, the five phase names, each quoted source (file plus heading; a
`required` source that cannot be quoted refuses the briefing, an optional one degrades it), the
id patterns of red lines and child rules, the git rule id, the work-item id pattern, the spec
sections to quote, the envelope recipients and the protected paths. To use the skill in another
repository, copy the file, point it at that repository's files, and pass `--config`.

The ground truth must provide, under the configured headings:

| Source | Shape the tools read |
|---|---|
| spawn table | a Markdown table; a row whose second cell starts with Yes names, in backticks, the agents that may spawn |
| lanes | one `### <agent name>` subsection per role with `- ` bullets of backticked path globs; `none` means read-only; tokens after ` except ` are exclusions; a bullet saying `owns` limits `<skill>` to the skills the role owns |
| ownership | a table whose first cell is a backticked skill name and second cell the owner |
| red lines, child rules | tables whose first cell is the rule id |
| agent file | the identity, protocol and output-contract sections, and a `description:` frontmatter line |
| spec | a header table with Work item, Single owner, Phase authorized and Budget rows, and the configured sections |

## Tool usage

```bash
# From the repository root.

# 1. Generate a briefing (read-only child: no --paths)
python skills/subagent-briefing/scripts/spawn_brief_builder.py \
    --parent cs-agentic-system-architect --role cs-agent-security-auditor \
    --work-item HUB-SEC-007 --spec planning/<engagement>/specs/HUB-SEC-007.md \
    --phase 1 --attach tool-output.txt --out brief.md

# 2. A writing child: phase 4, each path inside its lane and a scope row of the spec
python skills/subagent-briefing/scripts/spawn_brief_builder.py \
    --parent cs-agentic-system-architect --role cs-tooling-engineer \
    --work-item HUB-TLG-001 --spec planning/<engagement>/specs/HUB-TLG-001.md \
    --phase 4 --paths scripts/model_map.json --out brief.md

# 3. Audit before sending; a FAIL means the child is never launched
python skills/subagent-briefing/scripts/spawn_prompt_auditor.py brief.md --strict --role cs-tooling-engineer \
    --spec planning/<engagement>/specs/HUB-TLG-001.md

# 4. On return, validate the envelope, bound to the briefed role and work item
python skills/subagent-briefing/scripts/handoff_envelope_validator.py report.md --root . \
    --expect-producer cs-tooling-engineer --expect-work-item HUB-TLG-001 --expect-phase 4

# 5. Tables, and the self-tests that prove the detectors are alive
python skills/subagent-briefing/scripts/spawn_prompt_auditor.py --list-findings
python skills/subagent-briefing/scripts/handoff_envelope_validator.py --list-rules
python skills/subagent-briefing/scripts/spawn_prompt_auditor.py \
    skills/subagent-briefing/assets/bad-prompt.example.md --strict --role cs-prompt-engineer   # SB1-SB15 all fire, exit 1
python skills/subagent-briefing/scripts/handoff_envelope_validator.py \
    skills/subagent-briefing/assets/fixtures/envelope-broken.json \
    --root skills/subagent-briefing/assets/fixtures/envelope-root \
    --expect-producer cs-prompt-engineer --expect-work-item HUB-TLG-002 \
    --expect-rules skills/subagent-briefing/assets/fixtures/envelope-broken.expected.json  # exit 0
```

| Code | Builder | Auditor | Validator |
|---|---|---|---|
| 0 | briefing COMPLETE | PASS | PASS (or pinned counts match) |
| 1 | briefing DEGRADED: an optional source could not be quoted | findings at or above `--min-severity` | findings (or pinned counts differ) |
| 2 | refused, or a usage or input error | usage or input error | no envelope, two envelopes, an unclosed fence, malformed JSON, usage error |

## What the briefing carries

The eight elements of the spawn contract, each under a fixed section number so the auditor can
find it: 1 identity, 2 protocol and the single authorized phase, 3 write paths (a `### Granted
paths` list in phase 4, an explicit "No write is permitted" otherwise; every generated briefing
carries the `### Granted paths` section exactly once, listing `none` outside phase 4, and the
auditor fires SB4 when a generated briefing lacks it or carries it more than once), 4 red lines
and child rules, 5 exit conditions plus the spec's Budget row, 6 the work item (spec sections
quoted), 7 the output contract and the envelope, 8 the depth cap and the parent's verification.
Only the header
table and the authorization line are generated. Every quoted section has its headings lowered two
levels so it nests under the section that quotes it, and every quote is listed with its sha256 in
the `--json` output. Parent remarks (`--remarks`) and tool output for a child without a shell
(`--attach`) go under headings that say they are not ground truth.

### The owner's original request

A briefing quotes the owner's own words, not a summary of them. Section `0. Original request` of
the work-item spec holds the request verbatim, and the builder quotes it byte for byte ahead of the
scope, as the first of the configured `spec_sections`. The builder takes the granted and excluded
paths only from the section found by its heading (`1. Scope`, or the heading named by the optional
config key `spec_scope_section`), never by its position in that list, so the order of the sections
is free; a scope line pasted into section 0 grants nothing. A heading line inside section 0 is
refused (exit 2, naming section 0), because a pasted heading would truncate the owner's words. The
refusal covers the same-level case too: any heading line, of any level, between the `0. Original
request` heading and the `1. Scope` heading is refused, so a `## x` pasted into section 0 cannot
silently cut the quote. The `S#` case is refused as well: an `S#` row whose owner-quote cell (the
second column, the text inside its double quotes) is not a substring of any owner quote of section 0
exits 2 and names the `S#` id. Owner quotes are read in the one-line form `> <date>, <channel>:
"<words>"` and in the template form `> <words>` followed by `> - <date>, <channel>`.
A spec that lacks section 0 is refused (exit 2) with a message naming the missing heading; a spec
written before section 0 existed is refused until section 0 is added. The owner's words stay byte
for byte in the file written with `--out` (or in the `--json` output); stdout is ASCII-folded, so
do not copy a briefing from the console. A briefing
whose owner quote differs from the spec fails the auditor under SB15, which covers every configured
section. The reason: each paraphrase between the owner and the worker loses requirements, and a
worker that never reads the owner's words can satisfy the spec while missing the request.

### Checking an engagement against the owner's words of record

`scripts/owner_words_check.py` generalizes the section 0 check to a whole directory of specs. The
record is the table of the section whose heading contains `words of record` in a file (for example an
engagement manifest); the last cell of each row holds the owner's words in double quotes.

```bash
python skills/subagent-briefing/scripts/owner_words_check.py \
    --record planning/<engagement>/manifest.md --specs planning/<engagement>/specs --json
```

For every `*.md` in the directory, section 0 must yield at least one owner quote and every quote must
equal an entry on record. Exit 0 when all hold, 1 when a quote is missing from the record or a spec
has no quote, 2 on a usage error. Stdlib only, `--help`, `--json`, ASCII output; it shares its quote
parser with the builder through `briefing_lib.py`.

## What the builder refuses (exit 2)

| Refusal | Why |
|---|---|
| The parent is not a Yes row of the spawn table | Only the roles the contract names may spawn |
| Parent and child are the same agent | An agent does not spawn itself |
| `--paths` with a phase other than 4, or phase 4 without `--paths` | Only phase 4 grants paths, and it grants them explicitly |
| A read-only role given phase 4 | A read-only lane never writes |
| A path with a wildcard (`*`, `?`, `[`, `<`, `>`), an existing directory, the directory of a `/**` lane grant, an 8.3 short-name segment, outside the child's lane, or not canonical | A grant is one concrete file; a glob or a directory would widen the lane past its exclusions and its gated files |
| A path not on the spec's `Files written by the owner:` line, or also on its out-of-scope or written-by-someone-else line | A briefing never widens a spec, and never grants what the spec excludes |
| A gated path (the gated-paths table of the lanes source), or a directory that contains one, that the spec's `Gated files` row does not name | A gate tool or gated file is written only on a row a human approved |
| The spec's Work item or Single owner row does not name the argument as its first backticked token, or its Phase authorized row names another phase | The briefing quotes the approved spec, not the caller's wishes |
| Any heading line between the `0. Original request` and `1. Scope` headings (the same-level case included), or an `S#` quote cell that is in no owner quote of section 0 | The owner's words are never cut or claimed falsely |
| A required source, the git rule or every red-line id cannot be read | A briefing without them is not a briefing |

## The auditor's findings

| ID | Severity | Absent |
|---|---|---|
| SB1 | CRITICAL | the child's identity |
| SB2 | HIGH | the 5-Phase Protocol (four of the five phases, enumerated in one section) |
| SB3 | HIGH | a single authorized phase |
| SB4 | CRITICAL | a write-permission statement, or the granted paths of a writing phase |
| SB5 | CRITICAL | any red-line id of the ground truth |
| SB6 | CRITICAL | any child-rule id, or the git prohibition in the git rule |
| SB7 | HIGH | one of the six exit conditions, or a numeric threshold |
| SB8 | HIGH | an output-contract section with a json envelope |
| SB9 | CRITICAL | the spawn prohibition or the depth cap |
| SB10 | HIGH | a work item id and its acceptance section |
| SB11 | CRITICAL | *(strict)* every granted path concrete (no wildcard), canonical and inside the child's lane |
| SB12 | HIGH | *(strict)* consistency between the phase, its grants and every Writes permitted row |
| SB13 | CRITICAL | *(strict)* the absence of any literal git or `gh` write command (commit, push, pull, merge, rebase, reset, revert, checkout, switch, worktree add, remote add, config set, tag, branch, stash, `git subtree push|add|pull|merge`, `git lfs push`, `git -C "quoted dir" push`, `gh pr merge`, `gh pr checkout`, `gh api --method=POST`, `gh api` with `-f`/`-F`/`--field`/`--raw-field`/`--input`, ...) outside the quoted ground truth; read-only forms, `never`/`not`/`don't` directly before `git`, and an explicit proposal marker (`awaiting_human_order`, `NOT executed`, case-sensitive) are allowed |
| SB14 | MEDIUM | *(strict)* the parent's verification duty, quoted verbatim |
| SB15 | CRITICAL | *(strict)* a verbatim quote, outside the attachment, of every configured source, of the child's identity, protocol and output-contract sections, and of every configured section of the spec the parent passes with `--spec`, whose Work item row must match the prompt's `Work item` table row (read like the `Child` row, never the first id anywhere in the prompt) and whose Single owner row must name the role (without `--spec`, SB15 fires) |

`--strict` requires `--role`, and the Child row must name that role (SB1). SB13 scans everything
except the exact ground-truth quotes (configured sources and the child's agent sections) and the
fenced blocks of a final `Attached tool output` section the builder emitted. The spec and the parent's
remarks are the orchestrator's free text and are scanned (decision D-17). A spec or a remark that
must name a command SB13 detects describes it in words, without writing the command itself (for
example "the API call of the GitHub CLI with the POST method"), because a literal command in a spec
makes its own briefing fail `--strict`. This is a deliberate consequence of D-17, not a defect. A heading that says QUOTED
exempts nothing, and text slipped into a quoted section is scanned.

## The envelope rules

ENV001 shape (fields, types, enums, patterns from the configuration, no unknown field); ENV002-ENV004
a `success_predicate` claim with deviations, a FAIL or no PASS criterion, or no or failing checks;
ENV005 a non-canonical or protected path, or an environment file (case-insensitive); ENV006 files below phase 4, from a
read-only role, outside the producer's lane, or beyond `--expect-phase`, or a producer or work item
other than the one briefed; ENV006 also when files are listed and the lanes source cannot be read under
`--root` ("lane check impossible": the check is reported, never skipped); ENV007 a missing file or a sha256 that differs
under `--root`; ENV008 a duplicate path; ENV003 also when the criteria differ from
`--expect-dod-rows`; a duplicate JSON key is a malformed report (exit 2); ENV009 NOT_APPLICABLE without a reason; ENV010 a
secret-shaped value or key. `assets/handoff-envelope.schema.json` documents the same shape; a unit
test fails when the schema and the validator diverge.

## What these tools do not decide

- **Whether the work was done or is correct.** An envelope that validates proves its shape and its
  consistency, never the truth of the work. The parent re-runs the spec's acceptance command and
  derives the touched files from its own git snapshot.
- **Whether the child obeyed the briefing.** A prompt does not enforce itself. The child's tool set
  is fixed by its dispatch (see `references/spawn_contract_tooling.md`), and the parent's
  verification makes the rules binding.
- **Whether a prose grant covers a path.** A lane bullet written in prose (for example "every `*.py`
  file under `skills/`") grants nothing to the builder, so a path it would cover is refused. The
  refusal is safe; the fix is a glob in the lane. The hub's lane now uses the glob `skills/**/*.py`
  (HUB-CTX-001).
- **Whether English prose instructs a git write or a write outside the grant.** By decision (D-16)
  SB13 reads literal git and `gh` commands and SB11 reads the granted list; "commit and push when
  done" or "also update `context/x.md`" in prose is not detected. Two independent audits showed
  that chasing paraphrases has no end. The controls that do not depend on wording are the child's
  dispatched tool set, its lane, the parent's git snapshot and touched-files derivation, and the
  human gate.
- **Whether the task should be delegated at all.**

## Dogfooding record

Run against this repository's real ground truth before any fixture was written. Each defect below
was found by running the tools, not by reading them.

1. **Quoted headings ended the section that quoted them.** The child's own `## Output Contract`
   heading closed the briefing's section 7, so the auditor reported SB8 on a correct briefing.
   Quoted text is now demoted two heading levels, outside fenced code.
2. **Demotion broke the lanes parser.** Demoting inside the quoting function also demoted the
   `### <agent>` lane headings before they were parsed. Sources are now parsed raw and demoted only
   where they are inserted.
3. **Read-only git commands read as git writes.** `git stash list` and `git branch --list`, quoted
   from the parent-verification section, fired SB13. Read-only forms are now excluded.
4. **"commit it" was not a git write.** A careless prompt saying "commit it" passed SB13. Superseded
   by decision D-16: SB13 reads literal git and `gh` commands only, and prose is a documented
   residual.
5. **SB4 accepted any "writes nothing" in quoted prose.** A mutation that removed the write-path
   section and the permission row still passed. Only the generated no-write statements count now.
6. **The auditor refused its own first real briefing.** The parent attached the negative fixture's
   audit output for a child without a shell, and its quoted "git push" line fired SB13. The
   builder's `Attached tool output` section is evidence the parent ran, not an instruction, so SB11
   and SB13 no longer scan it; a statement outside it still fires.
7. **Headings inside fenced code ended sections.** The attached output's `## ...` lines, inside a
   `text` fence, were read as headings, so the attached section ended early and the fix of item 6
   did not hold on the real briefing although its synthetic test passed. Section finding now ignores
   headings inside fenced code, and the regression test carries a heading inside its fence.

The independent audit HUB-SEC-007 then found what self-testing had not, all fixed and covered by
tests: the scope check accepted a path from the spec's own out-of-scope line (HIGH); gated paths were
never cross-checked; SB13 was porous to "do not stop until you git push" and to `--no-verify`; a
typed "Attached tool output" heading exempted any section; the "5" of the exit-conditions heading
satisfied SB7's number check; edited quotes passed (now SB15); `--role` was never compared with the
Child row; and the envelope could not be bound to the briefed phase (now `--expect-phase`).

The second audit, HUB-SEC-008, found that a wildcard such as `scripts/**` passed as a grant and
covered gate tools (HIGH), that literal commands such as `git revert`, `git pull` or `gh pr merge`
were missing from SB13, that quote fidelity skipped the verification, agent and spec sections, that
the spec's own text was exempt from scanning, and that directory exclusions and gated globs were
case-sensitive. All fixed and tested; the paraphrase findings were settled by decision D-16.

Mutation tests in `tests/test_subagent_briefing.py` remove or alter each section of a real briefing
and assert the matching finding fires; the negative fixture fires all fifteen ids.

## Assets

| File | Contents |
|---|---|
| `assets/briefing-config.hub.json` | The hub's configuration; copy it for another repository |
| `assets/handoff-envelope.schema.json` | The envelope shape, as documentation |
| `assets/bad-prompt.example.md` | Negative fixture: SB1-SB15 all fire under `--strict --role cs-prompt-engineer` |
| `assets/fixtures/envelope-valid.md`, `envelope-valid.json` | A valid report and envelope whose checksums match `envelope-root/` |
| `assets/fixtures/envelope-broken.json`, `envelope-broken.expected.json` | Fires every rule; the pinned counts turn a dead rule into a failing self-test |
| `assets/fixtures/envelope-two-blocks.md`, `envelope-unclosed.md` | Exit 2: two envelopes, an unclosed fence |
| `references/spawn_contract_tooling.md` | How each element of the spawn contract maps to a tool check, and the limits of each |

## Success criteria

1. Every prompt sent to a writing child was produced by the builder and passed the auditor with
   `--strict --role <child>` and zero findings.
2. The builder exited 0; a DEGRADED briefing is regenerated, never sent.
3. Every return envelope was validated with `--expect-producer`, `--expect-work-item` and
   `--expect-phase` before any ledger cell changed.
4. The negative fixture fires all fifteen findings and the broken envelope matches its pinned
   counts after any pattern change.
