#!/usr/bin/env python3
"""apipush.py <clone> <local commit> <branch> [--dry-run]

Recreate ONE local commit (on top of a parent that already exists on GitHub) as a commit on
librationhq/platform through the git data API, under a branch of this session's own prefix.

Refuses:
- a branch outside `consolidation-claude/` or `consolidation-claude-judge/`;
- a commit with more than one parent;
- any changed path that is walled or a workflow file;
- a symlink or submodule entry.

Proves the tree GitHub builds is byte-identical to the local commit's tree before it writes the ref.
Fast-forward only, unless the ref is new. Runs `git` with GIT_NO_LAZY_FETCH=1 and reads no
file outside the clone. Prints one JSON line.
"""
import base64, json, os, re, subprocess, sys, urllib.request

REPO = "https://api.github.com/repos/librationhq/platform"
WALLED = re.compile(r"^(sheets/|exchange/founder-lane/|exchange/sealed-lane/|crucible/ANSWERS|\.env)|DOSSIER|/\.env")
PREFIXES = ("consolidation-claude/", "consolidation-claude-judge/")


def git(clone, *args, binary=False):
    env = dict(os.environ, GIT_NO_LAZY_FETCH="1")
    out = subprocess.run(["git", "-C", clone, *args], capture_output=True, env=env, check=True).stdout
    return out if binary else out.decode()


def api(method, url, body=None):
    token = os.environ["GH_TOKEN"]
    req = urllib.request.Request(url, method=method, data=None if body is None else json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req) as r:
            return json.loads(r.read() or b"null")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise SystemExit(f"apipush: {method} {url.split('/platform')[1]} -> HTTP {e.code}")


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry = "--dry-run" in sys.argv
    if len(args) != 3:
        raise SystemExit(__doc__)
    clone, commit, branch = args
    if not branch.startswith(PREFIXES):
        raise SystemExit(f"apipush: refused: branch must start with one of {PREFIXES}")
    commit = git(clone, "rev-parse", commit).strip()
    parents = git(clone, "rev-list", "--parents", "-n", "1", commit).split()[1:]
    if len(parents) != 1:
        raise SystemExit("apipush: refused: the commit must have exactly one parent")
    parent = parents[0]
    if api("GET", f"{REPO}/git/commits/{parent}") is None:
        raise SystemExit(f"apipush: refused: parent {parent[:8]} is not on GitHub")
    entries = []
    raw = git(clone, "diff-tree", "-r", "--no-renames", "-z", parent, commit, binary=True).split(b"\0")
    i = 0
    while i < len(raw) - 1:
        meta, path = raw[i].decode(), raw[i + 1].decode()
        i += 2
        _, new_mode, _, new_sha, status = meta.lstrip(":").split()
        if WALLED.search(path):
            raise SystemExit(f"apipush: refused: a walled path is changed (class: walled; path withheld)")
        if path.startswith(".github/workflows/"):
            raise SystemExit(f"apipush: refused: workflow file {path} (workflow changes follow the publication rule)")
        if status == "D":
            entries.append({"path": path, "mode": "100644", "type": "blob", "sha": None})
            continue
        if new_mode not in ("100644", "100755"):
            raise SystemExit(f"apipush: refused: mode {new_mode} at {path}")
        data = git(clone, "cat-file", "blob", new_sha, binary=True)
        entries.append({"path": path, "mode": new_mode, "type": "blob", "sha": new_sha, "_data": data})
    local_tree = git(clone, "rev-parse", f"{commit}^{{tree}}").strip()
    message = git(clone, "log", "-1", "--format=%B", commit)
    if dry:
        print(json.dumps({"dry_run": True, "parent": parent, "commit": commit, "tree": local_tree,
                          "changes": [(e["path"], "D" if e["sha"] is None else "M/A") for e in entries]}))
        return
    for e in entries:
        if e["sha"] is None:
            continue
        blob = api("POST", f"{REPO}/git/blobs", {"content": base64.b64encode(e["_data"]).decode(), "encoding": "base64"})
        if blob["sha"] != e["sha"]:
            raise SystemExit(f"apipush: blob mismatch at {e['path']}")
    base_tree = api("GET", f"{REPO}/git/commits/{parent}")["tree"]["sha"]
    tree = api("POST", f"{REPO}/git/trees", {"base_tree": base_tree,
                                             "tree": [{k: v for k, v in e.items() if k != "_data"} for e in entries]})
    if tree["sha"] != local_tree:
        raise SystemExit(f"apipush: refused: GitHub's tree {tree['sha'][:8]} differs from the local tree {local_tree[:8]}")
    new = api("POST", f"{REPO}/git/commits", {"message": message, "tree": tree["sha"], "parents": [parent]})
    ref = api("GET", f"{REPO}/git/ref/heads/{branch}")
    if ref is None:
        api("POST", f"{REPO}/git/refs", {"ref": f"refs/heads/{branch}", "sha": new["sha"]})
    else:
        if ref["object"]["sha"] != parent:
            raise SystemExit(f"apipush: refused: {branch} is at {ref['object']['sha'][:8]}, not the commit's parent (fast-forward only)")
        api("PATCH", f"{REPO}/git/refs/heads/{branch}", {"sha": new["sha"], "force": False})
    print(json.dumps({"branch": branch, "commit": new["sha"], "tree": tree["sha"], "parent": parent,
                      "tree_equals_local": True, "changed": len(entries)}))


if __name__ == "__main__":
    main()
