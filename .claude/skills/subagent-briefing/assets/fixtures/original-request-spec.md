# HUB-TLG-921 - fixture: a work-item spec that carries the owner's original request

| Field | Value |
|---|---|
| Work item | `HUB-TLG-921` |
| Single owner | `cs-tooling-engineer` |
| Phase authorized | `4` |
| Gated files | `none` |
| Budget | 40 tool calls; `max_iterations` 3 |

## 0. Original request

Quoted verbatim from the owner, in the owner's language; immutable after issue.

> 2026-11-08, chat: "Quiero que cada briefing lleve mis palabras sin parafrasear"

| S# | Owner's words (verbatim quote) | Requirement derived for this item |
|---|---|---|
| S1 | "mis palabras sin parafrasear" | The briefing quotes this section byte for byte |

## 1. Scope

**Files written by the owner:** `scripts/model_map.json`.
**Written by someone else:** `none`.
**Out of scope:** `none`.

## 2. Content

Fixture content.

## 3. Acceptance

| # | Proves | Criterion | Check |
|---|---|---|---|
| A1 | S1 | the file exists | `test -f x` exits 0 |
