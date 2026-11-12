# Handoff: __NAME__

> Template usage: replace every `<...>`. The handoff reports; it does not decide. Findings are
> stated as found, never fixed in place, and every claim names the check that supports it.

## 1. Summary

<What was done, against which manifest, in three to five sentences. State the outcome plainly:
delivered, partial, or stopped, and by which exit condition.>

## 2. Gate status

| Gate | State | The owner's words (verbatim) | Date |
|---|---|---|---|
| <gate id> | <approved / edited / rejected / pending> | "<quote>" | <date> |

## 3. Manifest diff

What differs between the approved manifest and what was delivered. An empty diff is stated as empty.

| Item | Approved | Delivered | Reason |
|---|---|---|---|
| <file or component> | <as approved> | <as delivered> | <why it differs> |

## 4. Verification results

| Check | Command | Exit code | Expected | Result |
|---|---|---|---|---|
| <name> | <exact command> | <n> | <n> | <PASS / FAIL> |

## 5. Ledger

The work items of the engagement and the state each one closed in.

| Work item | Owner role | Class | Verdict | State |
|---|---|---|---|---|
| <id> | <role> | <S / M / L / IRREVERSIBLE> | <PASS / PASS_WITH_RISKS / FAIL / not required> | <closed / open> |

## 6. Budget

| Item | Limit | Used |
|---|---|---|
| Tool calls | <n> | <n, metered> |
| Audit cycles | <n> | <n> |

## 7. Open risks

Each risk has a severity and an owner. A risk is not an unfinished task: unfinished work is
listed in section 3 as a difference from the manifest.

| Risk | Severity | Owner |
|---|---|---|
| <risk> | <LOW / MEDIUM / HIGH> | <role or person> |

## 8. Observation

For work that runs, the captured evidence that it ran on real input: the command, the input and
where the output is stored. State "exempt" with the reason for templates, standards and packs
that have no run of their own.

| Artifact | Command | Input | Output stored at |
|---|---|---|---|
| <artifact> | <command> | <input> | <path> |

## 9. Items awaiting a human order

Every irreversible action that was proposed and not executed, each with its rollback consequence.

| Action | Rollback consequence |
|---|---|
| <action> | <what undoing it costs> |

## 10. Proposed atomic commits

These commits are proposals. No agent executes them: every commit, push or tag is the owner's,
on the owner's explicit order for that action.

| # | Message | Files |
|---|---|---|
| 1 | <type(scope): description> | <paths> |
