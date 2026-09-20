#!/usr/bin/env python3
"""Export the transactional ledger to a signed, diffable JSON snapshot.

The ledger (.workflow_state.db) is two things at once: a forensic record of what
was committed and audited, and live runtime state that mutates on every run and
carries WAL sidecars. Committing a mutating binary to git is bad practice;
ignoring it entirely throws away the chain of custody the delivery relies on.

This tool resolves that: the database stays out of version control, and its
forensic content is exported to text that reviews in a pull request like any
other file. Every committed_contracts checksum is carried through verbatim, and
the export itself is signed so tampering with the snapshot is detectable.

Read-only. Deterministic for a given database state. Standard library only.

Usage:
    python scripts/ledger_export.py
    python scripts/ledger_export.py --out documentation/delivery/ledger-export.json
    python scripts/ledger_export.py --verify documentation/delivery/ledger-export.json
"""

import argparse
import hashlib
import json
import os
import sqlite3
import sys

DEFAULT_DB = ".workflow_state.db"
DEFAULT_OUT = "documentation/delivery/ledger-export.json"

# Tables carried into the export, with the column order that defines the snapshot.
# staged_artifacts is deliberately excluded: it holds in-flight drafts, not
# committed record, and its contents are transient by design.
EXPORTED = {
    "committed_contracts": (
        "contract_id", "superstep", "contract_type", "producer_task",
        "sha256_checksum", "promoted_at"),
    "audit_feedback_log": (
        "feedback_id", "task_id", "attempt", "verdict", "score",
        "payload_hash", "remediation_status", "created_at"),
    "execution_ledger": (
        "task_id", "workflow_name", "superstep", "state", "attempt_count",
        "artifact_hash", "updated_at"),
    "approval_log": (
        "approval_id", "task_id", "workflow_name", "decision", "approver",
        "rationale", "approved_payload_sha256", "decided_at"),
}


def read_table(conn, table, columns):
    """Return rows as dicts, or None when the table does not exist."""
    try:
        cur = conn.execute("SELECT %s FROM %s;" % (", ".join(columns), table))
    except sqlite3.Error:
        return None
    return [dict(zip(columns, row)) for row in cur.fetchall()]


def build_export(db_path):
    if not os.path.exists(db_path):
        raise SystemExit("[LEDGER] database not found: %s" % db_path)
    conn = sqlite3.connect("file:%s?mode=ro" % db_path, uri=True, timeout=5.0)
    try:
        payload = {}
        missing = []
        for table, columns in sorted(EXPORTED.items()):
            rows = read_table(conn, table, columns)
            if rows is None:
                missing.append(table)
                continue
            # Sort by the first column so the export is stable regardless of the
            # order SQLite happens to return rows in.
            payload[table] = sorted(rows, key=lambda r: str(r[columns[0]]))
        version_row = read_table(conn, "schema_version", ("version",))
    finally:
        conn.close()

    export = {
        "$schema": "agentic-config-hub/ledger-export/v1",
        "source_database": os.path.basename(db_path),
        "schema_version": version_row[0]["version"] if version_row else None,
        "tables_missing": missing,
        "counts": {t: len(rows) for t, rows in sorted(payload.items())},
        "tables": payload,
    }
    # Sign the content, not the wrapper, so adding metadata later does not
    # invalidate an earlier signature comparison.
    canonical = json.dumps(payload, sort_keys=True, ensure_ascii=True,
                           separators=(",", ":"))
    export["content_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return export


def verify_export(path):
    """Recompute the signature of an existing export."""
    with open(path, encoding="utf-8") as fh:
        export = json.load(fh)
    recorded = export.get("content_sha256", "")
    canonical = json.dumps(export.get("tables", {}), sort_keys=True,
                           ensure_ascii=True, separators=(",", ":"))
    actual = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return recorded == actual, recorded, actual


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Export the transactional ledger to a signed JSON snapshot, "
                    "so its forensic content is version-controlled as reviewable "
                    "text while the mutating database stays out of git.")
    parser.add_argument("--db", default=DEFAULT_DB,
                        help="Path to the ledger database (default: %s)." % DEFAULT_DB)
    parser.add_argument("--out", default=None,
                        help="Write the export here (default: %s). Omit with "
                             "--json to print to stdout." % DEFAULT_OUT)
    parser.add_argument("--verify", metavar="PATH",
                        help="Recompute the signature of an existing export and "
                             "report whether it still matches.")
    parser.add_argument("--json", action="store_true",
                        help="Emit machine-readable JSON on stdout.")
    args = parser.parse_args(argv)

    if args.verify:
        ok, recorded, actual = verify_export(args.verify)
        if args.json:
            sys.stdout.write(json.dumps({
                "verified": ok, "recorded_sha256": recorded,
                "actual_sha256": actual, "path": args.verify}, indent=2) + "\n")
        else:
            sys.stdout.write("[LEDGER] %s: %s\n" % (
                args.verify, "signature VALID" if ok else "signature MISMATCH"))
            if not ok:
                sys.stdout.write("         recorded %s\n         actual   %s\n"
                                 % (recorded, actual))
        return 0 if ok else 1

    export = build_export(args.db)
    text = json.dumps(export, indent=2, sort_keys=True, ensure_ascii=True) + "\n"

    if args.out is None and args.json:
        sys.stdout.write(text)
        return 0

    out_path = args.out or DEFAULT_OUT
    out_dir = os.path.dirname(out_path)
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)

    if args.json:
        sys.stdout.write(json.dumps({
            "written": out_path,
            "counts": export["counts"],
            "content_sha256": export["content_sha256"],
        }, indent=2) + "\n")
    else:
        sys.stdout.write("[LEDGER] exported to %s\n" % out_path)
        for table, count in sorted(export["counts"].items()):
            sys.stdout.write("         %-22s %d rows\n" % (table, count))
        sys.stdout.write("         content SHA-256: %s\n" % export["content_sha256"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
