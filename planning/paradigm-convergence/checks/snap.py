"""Git + file snapshot (spawn-contract section 7) for paradigm-convergence.

Usage: snap.py take OUT.json | snap.py diff A.json [B.json]   (root from SNAP_ROOT, default the hub)

Copied from godot-amendment-001 (origin hub-backlog-1) and fixed for HUB-SEC-812 N6: `git status` runs
with `-z`, so paths with non-ASCII characters arrive raw instead of C-quoted and every write to them is
seen. Secret paths (S2) are recorded by size and modification time only.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys

ROOT = os.environ.get("SNAP_ROOT", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
SECRET = (".env", "settings.local.json", ".pem", ".key")


def git(*a):
    return subprocess.check_output(["git", "-C", ROOT] + list(a))


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def status_paths():
    raw = git("status", "--porcelain=v1", "-uall", "--ignored", "-z").split(b"\0")
    paths, i = [], 0
    while i < len(raw):
        entry = raw[i]
        i += 1
        if len(entry) < 4:
            continue
        code, path = entry[:2], entry[3:].decode("utf-8", "surrogateescape")
        paths.append(path)
        if code[:1] in (b"R", b"C"):
            i += 1  # the next field is the rename source
    return paths


def take():
    s = {"head": git("rev-parse", "HEAD").decode().strip(), "refs": git("for-each-ref").decode("utf-8", "replace"),
         "stash": git("stash", "list").decode("utf-8", "replace"),
         "worktrees": git("worktree", "list", "--porcelain").decode("utf-8", "replace")}
    gd = os.path.join(ROOT, ".git")
    s["git_config"] = sha(os.path.join(gd, "config"))
    hooks = os.path.join(gd, "hooks")
    s["hooks"] = {f: sha(os.path.join(hooks, f)) for f in sorted(os.listdir(hooks)) if os.path.isfile(os.path.join(hooks, f))}
    files = {}
    for path in status_paths():
        full = os.path.join(ROOT, path)
        if os.path.isfile(full):
            if any(path.endswith(x) or os.path.basename(path).startswith(".env") for x in SECRET):
                st = os.stat(full)
                files[path] = "size=%d mtime=%d" % (st.st_size, st.st_mtime)
            else:
                files[path] = sha(full)
        else:
            files[path] = "missing"
    s["files"] = files
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("mode", choices=["take", "diff"])
    ap.add_argument("a", help="output file (take) or the earlier snapshot (diff)")
    ap.add_argument("b", nargs="?", help="the later snapshot (diff; default: take one now)")
    ap.add_argument("--json", action="store_true", help="accepted for the script contract; output is always JSON")
    args = ap.parse_args()
    if args.mode == "take":
        with open(args.a, "w", encoding="utf-8") as fh:
            json.dump(take(), fh, indent=0, ensure_ascii=True)
        print("snapshot", args.a)
        return 0
    a = json.load(open(args.a, encoding="utf-8"))
    b = json.load(open(args.b, encoding="utf-8")) if args.b else take()
    git_same = all(a[k] == b[k] for k in ("head", "refs", "stash", "worktrees", "git_config", "hooks"))
    touched = sorted([p for p in b["files"] if a["files"].get(p) != b["files"][p]] +
                     [p for p in a["files"] if p not in b["files"]])
    print(json.dumps({"git_unchanged": git_same, "touched": touched}, indent=1, ensure_ascii=True))
    return 0 if git_same else 3


if __name__ == "__main__":
    sys.exit(main())
