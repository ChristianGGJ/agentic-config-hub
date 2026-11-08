"""Git + file snapshot (spawn-contract section 7), copied from hub-backlog-1. Root from SNAP_ROOT. Usage: snap.py take OUT.json | snap.py diff A.json [B.json]"""
import hashlib, json, os, subprocess, sys

ROOT = os.environ.get("SNAP_ROOT", "C:/Users/Chris/Documents/!_IA_Proyects/Git/agentic-config-hub")
SECRET = (".env", "settings.local.json", ".pem", ".key")


def git(*a):
    return subprocess.check_output(["git", "-C", ROOT] + list(a)).decode("utf-8", "replace")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def take():
    s = {"head": git("rev-parse", "HEAD").strip(), "refs": git("for-each-ref"),
         "stash": git("stash", "list"), "worktrees": git("worktree", "list", "--porcelain")}
    gd = os.path.join(ROOT, ".git")
    s["git_config"] = sha(os.path.join(gd, "config"))
    hooks = os.path.join(gd, "hooks")
    s["hooks"] = {f: sha(os.path.join(hooks, f)) for f in sorted(os.listdir(hooks)) if os.path.isfile(os.path.join(hooks, f))}
    files = {}
    for line in git("status", "--porcelain=v1", "-uall", "--ignored").splitlines():
        path = line[3:].strip().strip('"')
        if " -> " in path:
            path = path.split(" -> ")[1]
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
    if sys.argv[1] == "take":
        json.dump(take(), open(sys.argv[2], "w"), indent=0)
        print("snapshot", sys.argv[2])
        return 0
    a = json.load(open(sys.argv[2]))
    b = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else take()
    git_same = all(a[k] == b[k] for k in ("head", "refs", "stash", "worktrees", "git_config", "hooks"))
    touched = sorted([p for p in b["files"] if a["files"].get(p) != b["files"][p]] +
                     [p for p in a["files"] if p not in b["files"]])
    print(json.dumps({"git_unchanged": git_same, "touched": touched}, indent=1))
    return 0 if git_same else 3


if __name__ == "__main__":
    sys.exit(main())
