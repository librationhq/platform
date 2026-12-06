#!/usr/bin/env python3
"""Provision an offline Git worktree from an independently approved, complete, sanitized bundle.
The trusted producer screens all bundle bytes, names every allowed object and supplies the
manifest's SHA-256 separately. Source credentials and unscreened history stay with that producer.
An inventory of restricted object IDs is useful for local monitoring after ordinary commits.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import tempfile

OID = re.compile(r"[0-9a-f]{40}\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
RECORD = "agent-object-approval.json"
SETTING = "agentObjects.approvalSHA256"


def git(repo, *args, check=True):
    # Git options inherited from the caller must not redirect this inventory or
    # import to another object store. Neither operation needs any transport.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_ALLOW_PROTOCOL="",
               GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", LC_ALL="C", LANGUAGE="")
    proc = subprocess.run(["git", "--no-lazy-fetch", "--no-replace-objects", "-C", repo, *args],
                          env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if check and proc.returncode:
        raise ValueError("local Git operation refused or incomplete")
    return proc


def _no_duplicate_keys(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate key in object approval")
        obj[key] = value
    return obj


def approval(path, pin):
    raw = path.read_bytes()
    if not SHA256.fullmatch(pin) or hashlib.sha256(raw).hexdigest() != pin:
        raise ValueError("unverified object approval")
    spec = json.loads(raw, object_pairs_hook=_no_duplicate_keys)
    if not isinstance(spec, dict) or set(spec) != {"version", "bundle_sha256", "objects", "restricted", "refs"}:
        raise ValueError("invalid object approval fields")
    if type(spec["version"]) is not int or spec["version"] != 1 or not SHA256.fullmatch(spec["bundle_sha256"]):
        raise ValueError("unsupported object approval")
    for key in ("objects", "restricted"):
        ids = spec[key]
        if not isinstance(ids, list) or any(not isinstance(x, str) or not OID.fullmatch(x) for x in ids):
            raise ValueError("invalid object ID inventory")
        spec[key] = set(ids)
        if len(ids) != len(spec[key]):
            raise ValueError("duplicate object ID in inventory")
    if spec["objects"] & spec["restricted"]:
        raise ValueError("approved and restricted inventories overlap")
    refs = spec["refs"]
    if not isinstance(refs, dict) or set(refs) != {"main", "base", "candidate"} or any(
            not isinstance(x, str) or not OID.fullmatch(x) for x in refs.values()):
        raise ValueError("invalid approved revisions")
    return raw, spec


def _require_local_dir(path, *, required):
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        if required:
            raise ValueError("local inventory requires a self-contained object store")
        return None
    except OSError:
        raise ValueError("local inventory requires a self-contained object store")
    if not stat.S_ISDIR(st.st_mode):
        raise ValueError("local inventory requires a self-contained object store")
    return st


def _require_self_contained_objects(objects_dir):
    root_st = _require_local_dir(objects_dir, required=True)
    seen_dirs = {(root_st.st_dev, root_st.st_ino)}
    stack = [(os.fspath(objects_dir), ())]
    while stack:
        cur_dir, rel = stack.pop()
        try:
            with os.scandir(cur_dir) as entries:
                items = list(entries)
        except OSError:
            raise ValueError("local inventory requires a self-contained object store")
        for entry in items:
            if rel == ("info",) and entry.name.lower() in ("alternates", "http-alternates"):
                raise ValueError("local inventory requires a self-contained object store")
            try:
                st = os.lstat(entry.path)
            except OSError:
                raise ValueError("local inventory requires a self-contained object store")
            if stat.S_ISLNK(st.st_mode):
                raise ValueError("local inventory requires a self-contained object store")
            if rel == () and entry.name.lower() in ("info", "pack") and not stat.S_ISDIR(st.st_mode):
                raise ValueError("local inventory requires a self-contained object store")
            if stat.S_ISDIR(st.st_mode):
                key = (st.st_dev, st.st_ino)
                if key in seen_dirs:
                    raise ValueError("local inventory requires a self-contained object store")
                seen_dirs.add(key)
                stack.append((entry.path, rel + (entry.name.lower(),)))
            elif not stat.S_ISREG(st.st_mode):
                raise ValueError("local inventory requires a self-contained object store")


def inventory(repo):
    # Include unreachable objects. The separate-file lookup is metadata only.
    common = git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
    common_dir = Path(os.fsdecode(common.stdout.removesuffix(b"\n")))
    objects_dir = common_dir / "objects"
    _require_local_dir(objects_dir, required=True)
    promisor = git(repo, "config", "--get-regexp", r"^(extensions\.partialclone|remote\..*\.promisor)$", check=False)
    if promisor.returncode == 0:
        raise ValueError("local inventory requires a non-promisor object store")
    if promisor.returncode != 1:
        raise ValueError("local Git operation refused or incomplete")
    try:
        with os.scandir(objects_dir) as top_entries:
            pack_dirs = [entry.path for entry in top_entries if entry.name.lower() == "pack"]
    except OSError:
        raise ValueError("local inventory requires a self-contained object store")
    for pack_dir in pack_dirs:
        try:
            pack_st = os.lstat(pack_dir)
        except FileNotFoundError:
            continue
        except OSError:
            raise ValueError("local inventory requires a self-contained object store")
        if stat.S_ISDIR(pack_st.st_mode):
            try:
                with os.scandir(pack_dir) as entries:
                    if any(entry.name.lower().endswith(".promisor") for entry in entries):
                        raise ValueError("local inventory requires a non-promisor object store")
            except OSError:
                raise ValueError("local inventory requires a self-contained object store")
    _require_self_contained_objects(objects_dir)
    fmt = git(repo, "rev-parse", "--show-object-format").stdout.decode("ascii", "replace").strip()
    if fmt != "sha1":
        raise ValueError("approved object inventory requires a sha1 object store")
    ids = git(repo, "cat-file", "--batch-all-objects", "--unordered", "--batch-check=%(objectname)").stdout
    lines = ids.decode("ascii", "replace").splitlines()
    if any(not OID.fullmatch(x) for x in lines):
        raise ValueError("unexpected object ID format in local store")
    return set(lines)


def provision(bundle, record, pin, dest):
    bundle = Path(os.path.abspath(bundle))
    record = Path(os.path.abspath(record))
    dest = Path(os.path.abspath(dest))
    raw, spec = approval(record, pin)
    if not set(spec["refs"].values()) <= spec["objects"]:
        raise ValueError("a required revision is absent from the positive inventory")
    if os.path.lexists(dest):
        raise ValueError("destination already exists")
    # Verify the private copy before invoking Git. The independently supplied
    # approval covers the entire bundle, including any otherwise unreachable bytes.
    with tempfile.TemporaryDirectory(prefix=".approved-git-", dir=dest.parent) as folder:
        snapshot = Path(folder, "snapshot.bundle")
        digest = hashlib.sha256()
        with bundle.open("rb") as src, snapshot.open("xb") as out:
            while chunk := src.read(1024 * 1024):
                digest.update(chunk)
                out.write(chunk)
        if digest.hexdigest() != spec["bundle_sha256"]:
            raise ValueError("bundle does not match the approved digest")
        clone = Path(folder, "work")
        clone.mkdir()
        git(clone, "init", "--quiet", "--template=", "--initial-branch=main", "--object-format=sha1")
        git(clone, "config", "--local", "protocol.allow", "never")
        git(clone, "bundle", "verify", str(snapshot))
        git(clone, "bundle", "unbundle", str(snapshot))
        if inventory(clone) != spec["objects"]:
            raise ValueError("imported object IDs differ from the positive inventory")
        for name, oid in spec["refs"].items():
            if git(clone, "cat-file", "-t", oid).stdout.strip() != b"commit":
                raise ValueError("a required revision is not a commit")
            ref = "refs/heads/main" if name == "main" else "refs/heads/qualified/" + name
            git(clone, "update-ref", ref, oid)
        git(clone, "update-ref", "refs/remotes/origin/main", spec["refs"]["main"])
        git(clone, "fsck", "--connectivity-only", "--no-reflogs")
        git(clone, "checkout", "--quiet", "main")
        exclude = clone / ".git" / "info" / "exclude"
        exclude.parent.mkdir(parents=True, exist_ok=True)
        existing = exclude.read_text(encoding="utf-8") if exclude.exists() else ""
        if ".venv/" not in existing.splitlines():
            prefix = "\n" if existing and not existing.endswith("\n") else ""
            with exclude.open("a", encoding="utf-8") as out:
                out.write(prefix + ".venv/\n")
        (clone / ".git" / RECORD).write_bytes(raw)
        git(clone, "config", "--local", SETTING, pin)
        dest.mkdir(mode=0o700)  # claim the new name without replacing a concurrent creator
        try:
            clone.replace(dest)
        except OSError:
            dest.rmdir()
            raise
    return "approved offline clone ready; main, qualified/base and qualified/candidate are local"


def refusal(exc):
    # Approved filenames and inventory IDs stay out of diagnostics.
    return "object wall refused the operation: " + (str(exc) if type(exc) is ValueError else "unreadable input")


def sweep(repo, record=None, pin=None):
    if record is None:
        local = git(repo, "config", "--local", "--get", SETTING, check=False)
        common = git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
        record = Path(os.fsdecode(common.stdout.removesuffix(b"\n"))) / RECORD
        if local.returncode == 1 and not os.path.lexists(record):
            return "note", "no approved object inventory configured; coverage unavailable"
        if local.returncode:
            raise ValueError("missing local object approval pin")
        pin = local.stdout.decode("ascii").strip()
    _, spec = approval(record, pin)
    ids = inventory(repo)
    count = len(ids & spec["restricted"])
    return ("FAIL" if count else "ok"), f"{count} restricted objects present ({len(ids)} local object IDs examined)"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    clone = sub.add_parser("clone")
    clone.add_argument("bundle", type=Path)
    clone.add_argument("record", type=Path)
    clone.add_argument("pin")
    clone.add_argument("destination", type=Path)
    check = sub.add_parser("sweep")
    check.add_argument("repo", type=Path)
    check.add_argument("record", nargs="?", type=Path)
    check.add_argument("pin", nargs="?")
    args = parser.parse_args()
    try:
        if args.action == "clone":
            print(provision(args.bundle, args.record, args.pin, args.destination))
            return 0
        if (args.record is None) != (args.pin is None):
            raise ValueError("supply both the inventory and its independent pin")
        status, words = sweep(args.repo, args.record, args.pin)
        print(words)
        return 0 if status == "ok" else 1
    except (OSError, ValueError, TypeError) as exc:
        print(refusal(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
