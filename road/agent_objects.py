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
import zlib

OID = re.compile(r"[0-9a-f]{40}\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
FANOUT_DIR = re.compile(r"[0-9a-f]{2}\Z")
LOOSE_OBJECT = re.compile(r"[0-9a-f]{38}\Z")
LOOSE_OBJECT_TYPES = frozenset({b"blob", b"tree", b"commit", b"tag"})
LOOSE_READ_CHUNK = 65536
PACK_FILE = re.compile(r"pack-[0-9a-f]{40}\.(?:pack|idx|rev|bitmap|keep|mtimes)\Z")
COMMIT_GRAPH_FILE = re.compile(r"(?:commit-graph-chain|graph-[0-9a-f]{40}\.graph)\Z")
ALLOWED_EXTENSIONS = frozenset({b"objectformat", b"worktreeconfig", b"relativeworktrees", b"refstorage"})
TRUTHY_GIT_BOOL = frozenset({b"true", b"yes", b"on", b"1"})
SAFE_GIT_FLAGS = (
    "--no-pager",
    "--no-lazy-fetch",
    "--no-replace-objects",
    "-c", "core.fsmonitor=false",
    "-c", "log.showSignature=false",
    "-c", "gpg.program=false",
    "-c", "gpg.openpgp.program=false",
    "-c", "gpg.x509.program=false",
    "-c", "gpg.ssh.program=false",
    "-c", "gpg.ssh.allowedSignersFile=",
    "-c", "gpg.ssh.defaultKeyCommand=",
    "-c", f"core.hooksPath={os.devnull}",
    "-c", f"core.attributesFile={os.devnull}",
    "-c", "diff.external=",
    "-c", "core.pager=cat",
    "-c", "core.sshCommand=false",
    "-c", "core.askPass=false",
    "-c", "core.gitProxy=",
    "-c", "credential.helper=",
    "-c", "core.editor=false",
    "-c", "core.alternateRefsCommand=false",
    "-c", "protocol.allow=never",
    "-c", "core.multiPackIndex=true",
    "-c", "core.commitGraph=false",
    "-c", "i18n.logOutputEncoding=UTF-8",
    "-c", "diff.relative=false",
    "-c", "submodule.recurse=false",
    "-c", "diff.autoRefreshIndex=false",
    "-c", "diff.ignoreSubmodules=dirty",
    "-c", "status.submoduleSummary=false",
    "-c", "hook.post-index-change.enabled=false",
    "-c", "hook.post-checkout.enabled=false",
    "-c", "hook.reference-transaction.enabled=false",
    "-c", "hook.fsmonitor-watchman.enabled=false",
)
RECORD = "agent-object-approval.json"
SETTING = "agentObjects.approvalSHA256"


def _git_env(**extra):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") and k != "TWIN_CANARY_SHA256"}
    env.update(
        GIT_CONFIG_GLOBAL=os.devnull,
        GIT_CONFIG_NOSYSTEM="1",
        GIT_ALLOW_PROTOCOL="",
        GIT_NO_LAZY_FETCH="1",
        GIT_TERMINAL_PROMPT="0",
        LC_ALL="C",
        LANGUAGE="",
    )
    env.update(extra)
    return env


def _parse_config_list(raw):
    if not raw:
        return []
    parts = raw.split(b"\0")
    if parts[-1] != b"" or len(parts) % 2 != 1:
        raise ValueError("local Git operation refused or incomplete")
    entries = []
    for i in range(0, len(parts) - 1, 2):
        scope, item = parts[i], parts[i + 1]
        key, sep, val = item.partition(b"\n")
        has_val = bool(sep)
        first = key.find(b".")
        last = key.rfind(b".")
        if first <= 0 or last >= len(key) - 1:
            raise ValueError("local Git operation refused or incomplete")
        section = key[:first].lower()
        var = key[last + 1:].lower()
        subsection = None if first == last else key[first + 1:last]
        entries.append((scope, section, subsection, var, has_val, val))
    return entries


def _dynamic_config_overrides(repo):
    probe = subprocess.run(
        ["git", *SAFE_GIT_FLAGS, "-C", repo, "config", "--list", "--null", "--show-scope"],
        env=_git_env(),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if probe.returncode != 0 or probe.stderr:
        return None, subprocess.CompletedProcess(probe.args, probe.returncode or 128, b"", probe.stderr)
    try:
        entries = _parse_config_list(probe.stdout)
    except ValueError:
        return None, subprocess.CompletedProcess(probe.args, 128, b"", b"")
    overrides = []
    seen = set()

    def add(key_bytes, val_str):
        if key_bytes in seen:
            return
        seen.add(key_bytes)
        overrides.append((os.fsdecode(key_bytes), val_str))

    for scope, section, subsection, var, _has_val, _val in entries:
        if scope == b"command":
            continue
        if section == b"filter" and subsection is not None:
            add(b"filter." + subsection + b".clean", "")
            add(b"filter." + subsection + b".smudge", "")
            add(b"filter." + subsection + b".process", "")
            add(b"filter." + subsection + b".required", "false")
        elif section == b"diff" and subsection is not None:
            add(b"diff." + subsection + b".textconv", "")
            add(b"diff." + subsection + b".command", "")
            add(b"diff." + subsection + b".cachetextconv", "false")
        elif section == b"gpg" and subsection is not None:
            add(b"gpg." + subsection + b".program", "false")
            add(b"gpg." + subsection + b".allowedSignersFile", "")
            add(b"gpg." + subsection + b".defaultKeyCommand", "")
        elif section == b"protocol" and subsection is not None:
            add(b"protocol." + subsection + b".allow", "never")
        elif section == b"credential" and subsection is not None:
            add(b"credential." + subsection + b".helper", "")
        elif section == b"merge" and subsection is not None:
            add(b"merge." + subsection + b".driver", "")
        elif section == b"hook" and subsection is not None:
            add(b"hook." + subsection + b".enabled", "false")
        elif section == b"pager" and subsection is None:
            add(b"pager." + var, "false")
    return overrides, None


def _env_with_overrides(overrides):
    env = _git_env()
    if overrides:
        env["GIT_CONFIG_COUNT"] = str(len(overrides))
        for idx, (key, val) in enumerate(overrides):
            env[f"GIT_CONFIG_KEY_{idx}"] = key
            env[f"GIT_CONFIG_VALUE_{idx}"] = val
    return env


def git(repo, *args, check=True):
    # Git options inherited from the caller must not redirect this inventory or
    # import to another object store. Neither operation needs any transport.
    if args[:1] == ("init",) or args[:2] == ("config", "--list"):
        env = _git_env()
    else:
        overrides, failed = _dynamic_config_overrides(repo)
        if overrides is None:
            if check:
                raise ValueError("local Git operation refused or incomplete")
            return failed
        env = _env_with_overrides(overrides)
    env["GIT_GRAFT_FILE"] = ""
    proc = subprocess.run(["git", *SAFE_GIT_FLAGS, "-C", repo, *args],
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


def _check_repo_config(repo):
    proc = git(repo, "config", "--list", "--null", "--show-scope")
    if proc.stderr:
        raise ValueError("local inventory requires a self-contained object store")
    saw_local = False
    for scope, section, subsection, var, has_val, val in _parse_config_list(proc.stdout):
        if scope == b"command":
            continue
        if scope == b"local":
            saw_local = True
        if section == b"extensions":
            if subsection is None and var == b"partialclone":
                raise ValueError("local inventory requires a non-promisor object store")
            if subsection is None and var == b"objectformat":
                if not has_val or val.strip().lower() != b"sha1":
                    raise ValueError("approved object inventory requires a sha1 object store")
            elif subsection is None and var == b"refstorage":
                if not has_val or val.strip().lower() != b"files":
                    raise ValueError("local inventory requires a self-contained object store")
            elif subsection is not None or var not in ALLOWED_EXTENSIONS:
                raise ValueError("local inventory requires a self-contained object store")
        elif section == b"remote" and var in (b"promisor", b"partialclonefilter"):
            raise ValueError("local inventory requires a non-promisor object store")
        elif section == b"core" and var == b"worktree":
            raise ValueError("local inventory requires a self-contained object store")
        elif section == b"core" and subsection is None and var == b"multipackindex":
            if has_val and val.strip().lower() not in TRUTHY_GIT_BOOL:
                raise ValueError("local inventory requires a self-contained object store")
        elif section == b"core" and subsection is None and var == b"repositoryformatversion":
            if not has_val or val.strip() not in (b"0", b"1"):
                raise ValueError("local inventory requires a self-contained object store")
    if not saw_local:
        raise ValueError("local inventory requires a self-contained object store")


def _is_allowed_objects_dir(rel, name):
    if rel == ():
        return name in ("info", "pack") or bool(FANOUT_DIR.fullmatch(name))
    if rel == ("info",):
        return name == "commit-graphs"
    return False


def _is_allowed_objects_file(rel, name):
    if len(rel) == 1:
        parent = rel[0]
        if parent == "pack":
            return bool(PACK_FILE.fullmatch(name))
        if parent == "info":
            return name in ("packs", "commit-graph")
        if FANOUT_DIR.fullmatch(parent):
            return bool(LOOSE_OBJECT.fullmatch(name))
    elif rel == ("info", "commit-graphs"):
        return bool(COMMIT_GRAPH_FILE.fullmatch(name))
    return False


def _require_self_contained_objects(objects_dir):
    root_st = _require_local_dir(objects_dir, required=True)
    seen_dirs = {(root_st.st_dev, root_st.st_ino)}
    pack_entries = {}
    loose_objects = []
    stack = [(os.fspath(objects_dir), ())]
    while stack:
        cur_dir, rel = stack.pop()
        try:
            with os.scandir(cur_dir) as entries:
                items = list(entries)
        except OSError:
            raise ValueError("local inventory requires a self-contained object store")
        for entry in items:
            if rel == ("pack",) and entry.name.lower().endswith(".promisor"):
                raise ValueError("local inventory requires a non-promisor object store")
            try:
                st = os.lstat(entry.path)
            except OSError:
                raise ValueError("local inventory requires a self-contained object store")
            if stat.S_ISLNK(st.st_mode):
                raise ValueError("local inventory requires a self-contained object store")
            if stat.S_ISDIR(st.st_mode):
                if not _is_allowed_objects_dir(rel, entry.name):
                    raise ValueError("local inventory requires a self-contained object store")
                key = (st.st_dev, st.st_ino)
                if key in seen_dirs:
                    raise ValueError("local inventory requires a self-contained object store")
                seen_dirs.add(key)
                stack.append((entry.path, rel + (entry.name,)))
            elif stat.S_ISREG(st.st_mode):
                if not _is_allowed_objects_file(rel, entry.name):
                    raise ValueError("local inventory requires a self-contained object store")
                if rel == ("pack",):
                    stem, _, ext = entry.name.partition(".")
                    pack_entries.setdefault(stem, set()).add(ext)
                elif len(rel) == 1 and FANOUT_DIR.fullmatch(rel[0]):
                    loose_objects.append((rel[0] + entry.name, entry.path))
            else:
                raise ValueError("local inventory requires a self-contained object store")
    for exts in pack_entries.values():
        if not {"pack", "idx"} <= exts:
            raise ValueError("local inventory requires a self-contained object store")
    idx_paths = sorted(os.path.join(os.fspath(objects_dir), "pack", f"{stem}.idx") for stem in pack_entries)
    return idx_paths, sorted(loose_objects)


def _verify_loose_object(expected_oid, path):
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
    except OSError:
        raise ValueError("local Git operation refused or incomplete")
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("local Git operation refused or incomplete")
        decomp = zlib.decompressobj()
        digest = hashlib.sha1()
        header = bytearray()
        header_done = False
        expected_size = None
        body_len = 0
        saw_eof = False
        while True:
            chunk = os.read(fd, LOOSE_READ_CHUNK)
            if not chunk:
                break
            if saw_eof:
                raise ValueError("local Git operation refused or incomplete")
            data = decomp.decompress(chunk)
            if decomp.unused_data:
                raise ValueError("local Git operation refused or incomplete")
            if decomp.eof:
                saw_eof = True
            if data:
                digest.update(data)
                if not header_done:
                    nul = data.find(b"\0")
                    if nul == -1:
                        header.extend(data)
                        if len(header) > 64:
                            raise ValueError("local Git operation refused or incomplete")
                        continue
                    header.extend(data[:nul])
                    obj_type, sep, size_bytes = bytes(header).partition(b" ")
                    if (
                        not sep
                        or obj_type not in LOOSE_OBJECT_TYPES
                        or not size_bytes
                        or not all(48 <= b <= 57 for b in size_bytes)
                        or (len(size_bytes) > 1 and size_bytes[0] == 48)
                    ):
                        raise ValueError("local Git operation refused or incomplete")
                    expected_size = int(size_bytes.decode("ascii"))
                    header_done = True
                    body_len += len(data) - nul - 1
                else:
                    body_len += len(data)
                if expected_size is not None and body_len > expected_size:
                    raise ValueError("local Git operation refused or incomplete")
        if decomp.flush():
            raise ValueError("local Git operation refused or incomplete")
    except (OSError, zlib.error):
        raise ValueError("local Git operation refused or incomplete")
    finally:
        os.close(fd)
    if not saw_eof or not decomp.eof or decomp.unused_data or not header_done or body_len != expected_size:
        raise ValueError("local Git operation refused or incomplete")
    if digest.hexdigest() != expected_oid:
        raise ValueError("local Git operation refused or incomplete")


def inventory(repo):
    # Include unreachable objects. The separate-file lookup is metadata only.
    common = git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
    if common.stderr:
        raise ValueError("local Git operation refused or incomplete")
    common_dir = Path(os.fsdecode(common.stdout.removesuffix(b"\n")))
    git_dir_proc = git(repo, "rev-parse", "--path-format=absolute", "--git-dir")
    if git_dir_proc.stderr:
        raise ValueError("local Git operation refused or incomplete")
    git_dir = Path(os.fsdecode(git_dir_proc.stdout.removesuffix(b"\n")))
    if (
        os.path.lexists(common_dir / "info" / "grafts")
        or os.path.lexists(git_dir / "info" / "grafts")
        or os.path.lexists(common_dir / "shallow")
        or os.path.lexists(git_dir / "shallow")
    ):
        raise ValueError("local inventory requires a self-contained object store")
    objects_dir = common_dir / "objects"
    _require_local_dir(objects_dir, required=True)
    _check_repo_config(repo)
    idx_paths, loose_objects = _require_self_contained_objects(objects_dir)
    fmt_proc = git(repo, "rev-parse", "--show-object-format")
    if fmt_proc.stderr:
        raise ValueError("local Git operation refused or incomplete")
    fmt = fmt_proc.stdout.decode("ascii", "replace").strip()
    if fmt != "sha1":
        raise ValueError("approved object inventory requires a sha1 object store")
    for idx_path in idx_paths:
        vproc = git(repo, "verify-pack", "--", idx_path)
        if vproc.stderr:
            raise ValueError("local Git operation refused or incomplete")
    for expected_oid, loose_path in loose_objects:
        _verify_loose_object(expected_oid, loose_path)
    proc = git(repo, "cat-file", "--batch-all-objects", "--unordered", "--batch-check=%(objectname)")
    if proc.stderr:
        raise ValueError("local Git operation refused or incomplete")
    lines = proc.stdout.decode("ascii", "replace").splitlines()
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
