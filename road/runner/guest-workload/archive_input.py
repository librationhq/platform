"""Verify the packer's USTAR stream and build a clean per-job Git index."""
import json
from pathlib import Path
import re
import subprocess
import sys
import tarfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from job_input import MAX_FILE, MAX_FILES, MAX_SOURCE, Refusal, permitted, require, tier

BLOCK = tarfile.BLOCKSIZE
ZERO = bytes(BLOCK)
MANIFEST_LIMIT = 512
GIT_ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_ATTR_NOSYSTEM": "1", "GIT_ALLOW_PROTOCOL": "",
           "GIT_TERMINAL_PROMPT": "0"}
SHA = re.compile(r"[0-9a-f]{40}")


def exact(stream, n):
    data = stream.read(n)
    require(len(data) == n, "archive is truncated")
    return data


def manifest(data):
    try:
        item = json.loads(data.decode("ascii"))
    except ValueError:
        raise Refusal("archive manifest is invalid") from None
    require(isinstance(item, dict) and set(item) == {"schema", "sha", "job", "group"}, "archive manifest is invalid")
    job, group = item["job"], item["group"]
    require(item["schema"] == "libration-job-input-1" and isinstance(item["sha"], str) and SHA.fullmatch(item["sha"])
            and ((job == "suite" and type(group) is int and 1 <= group <= 8) or (job == "fixed" and group is None)),
            "archive manifest is invalid")
    canonical = {key: item[key] for key in ("schema", "sha", "job", "group")}
    require(data == json.dumps(canonical, separators=(",", ":")).encode("ascii") + b"\n", "archive manifest is noncanonical")
    return canonical


def member(header):
    try:
        info = tarfile.TarInfo.frombuf(header, "utf-8", "strict")
        canonical = tarfile.TarInfo(info.name)
        canonical.mode, canonical.size = info.mode, info.size
        require(canonical.tobuf(format=tarfile.USTAR_FORMAT, encoding="utf-8", errors="strict") == header,
                "archive member is not a canonical USTAR regular file")
    except (tarfile.TarError, ValueError):
        raise Refusal("archive member is not a canonical USTAR regular file") from None
    return info


def extract(stream, directory):
    """Write only regular files below the caller's new, private directory."""
    tree = directory / "tree"
    tree.mkdir(mode=0o700)
    walls = tier.load_map()
    header = member(exact(stream, BLOCK))
    require(header.name == "manifest.json" and header.mode == 0o444 and 0 < header.size <= MANIFEST_LIMIT,
            "archive manifest must be the first member")
    raw = exact(stream, header.size)
    selected = manifest(raw)
    padding = -header.size % BLOCK
    require(exact(stream, padding) == bytes(padding), "archive member padding is invalid")
    (directory / "manifest.json").write_bytes(raw)
    offset = BLOCK + header.size + padding
    files, total, previous = [], 0, ""
    while (header_bytes := exact(stream, BLOCK)) != ZERO:
        info = member(header_bytes)
        path = info.name.removeprefix("tree/")
        try:
            require(info.name.startswith("tree/") and path > previous and permitted(path, walls),
                    "archive path is forbidden, duplicate, or out of order")
        except tier.PortableNameError:
            # A mismatched interpreter is a preparation failure, regardless of the input.
            tier._require_portable_database()
            raise Refusal("archive path is not portable") from None
        require(info.mode in {0o644, 0o755} and 0 <= info.size <= MAX_FILE, "archive source mode or size is invalid")
        total += info.size
        require(total <= MAX_SOURCE and len(files) < MAX_FILES, "archive source limits exceeded")
        target = tree / path
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with target.open("xb") as output:
            remaining = info.size
            while remaining:
                chunk = exact(stream, min(remaining, 1024 * 1024))
                output.write(chunk)
                remaining -= len(chunk)
        target.chmod(info.mode)
        padding = -info.size % BLOCK
        require(exact(stream, padding) == bytes(padding), "archive member padding is invalid")
        offset += BLOCK + info.size + padding
        files.append((path, info.mode))
        previous = path
    offset += 2 * BLOCK
    require(exact(stream, BLOCK) == ZERO, "archive tail is invalid")
    tail = -offset % tarfile.RECORDSIZE
    require(stream.read(tail + 1) == bytes(tail), "archive tail is truncated or noncanonical")
    require(files and not tier.twins(path for path, _ in files), "archive path inventory is empty or nonportable")
    index(tree, files)
    return selected


def git(tree, *words, data=None, source=None):
    command = subprocess.run(["/usr/bin/git", "-C", str(tree), *words], input=data, stdin=source,
                             env=GIT_ENV, capture_output=True, timeout=30)
    require(command.returncode == 0, "guest Git inventory could not be prepared")
    return command.stdout


def index(tree, files):
    git(tree, "init", "--quiet", "--template=", "--object-format=sha1")
    records = bytearray()
    for path, mode in files:
        with (tree / path).open("rb") as source:
            oid = git(tree, "hash-object", "-w", "--stdin", "--no-filters", source=source)
        require(re.fullmatch(rb"[0-9a-f]{40}\n", oid), "guest Git returned an invalid object ID")
        records.extend(f"100{mode:o} ".encode("ascii") + oid.rstrip(b"\n") + b"\t" + path.encode("utf-8") + b"\0")
    git(tree, "update-index", "-z", "--index-info", data=records)
    require(git(tree, "ls-files", "-z") == b"".join(path.encode("utf-8") + b"\0" for path, _ in files),
            "guest Git index differs from verified archive paths")
