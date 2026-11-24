#!/usr/bin/env python3
"""Seal an exact sparse checkout for one offline runner guest."""
import argparse
import base64
import binascii
from contextlib import ExitStack, contextmanager
import ctypes
import errno
import hashlib
import io
import json
import os
from pathlib import Path
import re
import secrets
import ssl
import stat
import subprocess
import sys
import tarfile
import tempfile

if not sys.flags.isolated:
    sys.exit("job input: invoke the installed packer with Python -I")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import scan
import tier

SHA = r"[0-9a-f]{40}"
DIR = os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY
READ = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
MAX_METADATA = 16 * 1024**2
MAX_REF = 4096
MAX_FILE = 16 * 1024**2
MAX_SOURCE = 256 * 1024**2
MAX_FILES = 8192
PRIVATE_NAMES = {
    ".git", ".gitconfig", ".git-credentials", ".netrc", ".npmrc", ".pypirc", ".aws", ".ssh", ".gnupg",
    ".runner", ".runner_migrated", ".credentials", ".credentials_rsaparams", "id_rsa", "id_ed25519",
}
KEY_SUFFIXES = (".key", ".p12", ".pfx", ".ppk")
CERTIFICATE_SUFFIX = ".pem"
CERTIFICATE_FIXTURES = re.compile(r"packages/[^/]+/tests/(?:fixtures|golden)/.+")
FIXTURE_TEXT = re.compile(rb"[A-Za-z]{1,16}(?: [A-Za-z]{1,16}){2,7}\.?")
ACL_TYPE_EXTENDED = 0x00000100  # Darwin sys/acl.h


class Refusal(Exception):
    """An input could not be proved safe to export."""


def require(condition, reason):
    if not condition:
        raise Refusal(reason)


@contextmanager
def beneath(root, parts, flags):
    """Keep every ancestor descriptor open, and refuse links while descending."""
    with ExitStack() as closed:
        parent = root
        device = os.fstat(root).st_dev
        for index, part in enumerate(parts):
            flag = flags if index == len(parts) - 1 else DIR
            parent = os.open(part, flag, dir_fd=parent)
            closed.callback(os.close, parent)
            # The worktree must not contain mounted or linked paths to other storage.
            require(os.fstat(parent).st_dev == device, "checkout contains a mounted path")
        yield parent


@contextmanager
def directory(path):
    require(path.parts[0] == "/" and ".." not in path.parts, "use a clean absolute directory path")
    root = os.open("/", DIR)
    try:
        with ExitStack() as closed:
            folder = root
            for part in path.parts[1:]:
                folder = os.open(part, DIR, dir_fd=folder)
                closed.callback(os.close, folder)
            yield folder
    finally:
        os.close(root)


def regular(root, parts, limit):
    with beneath(root, parts, READ) as file:
        info = os.fstat(file)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= limit,
                "unsafe checkout file or size limit exceeded")
        with os.fdopen(os.dup(file), "rb") as content:
            data = content.read(limit + 1)
        require(len(data) == info.st_size, "checkout changed while reading a file")
        return data, info.st_mode


def current_head(meta, scratch, objects):
    head = regular(meta, ("HEAD",), MAX_REF)[0].removesuffix(b"\n")
    # Git permits five lookups including the terminal OID. Keep ref names as filesystem bytes.
    for _ in range(4):
        if not head.startswith(b"ref: "):
            break
        ref = head.removeprefix(b"ref: ")
        require(ref.startswith(b"refs/heads/") and b"\0" not in ref, "invalid checked-out ref")
        git_metadata(scratch, objects, "check-ref-format", ref, failure="invalid checked-out ref")
        try:
            head = regular(meta, ref.split(b"/"), MAX_REF)[0].removesuffix(b"\n")
        except FileNotFoundError:
            refs = regular(meta, ("packed-refs",), MAX_METADATA)[0]
            matches = []
            for line in refs.split(b"\n"):
                oid, _, name = line.partition(b" ")
                if name == ref:
                    matches.append(oid)
            require(len(matches) == 1, "checked-out ref was not found")
            head = matches[0]
    require(re.fullmatch(SHA.encode("ascii"), head), "invalid checked-out SHA")
    return head.decode("ascii")


def git_metadata(git_dir, objects, *args, failure="trusted Git could not read the local metadata"):
    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
           "GIT_NO_LAZY_FETCH": "1", "GIT_NO_REPLACE_OBJECTS": "1", "GIT_OPTIONAL_LOCKS": "0",
           "GIT_TERMINAL_PROMPT": "0", "GIT_ALLOW_PROTOCOL": "", "GIT_OBJECT_DIRECTORY": str(objects)}
    with subprocess.Popen(["/usr/bin/git", "--git-dir", str(git_dir), *args], env=env, cwd=git_dir,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as child:
        result = child.stdout.read(MAX_METADATA + 1)
        if len(result) > MAX_METADATA:
            child.kill()
            raise Refusal("Git metadata size limit exceeded")
        require(child.wait() == 0, failure)
    return result


def permitted(path, walls, *, refuse_credentials=False):
    """Project declared sparse omissions and reject reserved names at either boundary."""
    require(path and all(p not in {"", ".", ".."} for p in path.split("/")) and
            "\\" not in path and not scan.CONTROL.search(path), "nonportable checkout path")
    folded = tier.fold(path).split("/")
    if any(part.startswith(".env") for part in folded) or tier.classify(path, walls)[0] == "WALL-FOUNDER":
        return False
    reserved = (any(part in PRIVATE_NAMES or part.endswith(KEY_SUFFIXES) for part in folded)
                or any(part.endswith(CERTIFICATE_SUFFIX) for part in folded[:-1]))
    require(not (refuse_credentials and reserved), "reserved credential path in checkout inventory")
    return not reserved


def certificate_der(decoded, pem):
    # Check that the envelope contains exactly one DER sequence before parsing its X.509 structure.
    if len(decoded) < 3 or decoded[0] != 0x30:
        return False
    size, start = decoded[1], 2
    if size & 0x80:
        width = size & 0x7f
        if not 1 <= width <= 4 or start + width > len(decoded) or decoded[start] == 0:
            return False
        size = int.from_bytes(decoded[start:start + width], "big")
        if size < 128:
            return False
        start += width
    if not size or start + size != len(decoded):
        return False
    try:
        ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT).load_verify_locations(cadata=pem.decode("ascii"))
    except ssl.SSLError:
        return False
    return True


def check_public_certificate(path, data):
    lines = data.replace(b"\r\n", b"\n").removesuffix(b"\n").split(b"\n")
    reason = "PEM input is not a single public certificate or contains credential material"
    require(len(lines) >= 3 and lines[0] == b"-----BEGIN CERTIFICATE-----"
            and lines[-1] == b"-----END CERTIFICATE-----"
            and all(re.fullmatch(rb"[A-Za-z0-9+/=]{1,64}", line) for line in lines[1:-1]), reason)
    encoded = b"".join(lines[1:-1])
    try:
        decoded = base64.b64decode(encoded, validate=True)
    except binascii.Error:
        raise Refusal(reason) from None
    fixture_text = (len(decoded) <= 96 and CERTIFICATE_FIXTURES.fullmatch(tier.fold(path))
                    and FIXTURE_TEXT.fullmatch(decoded))
    require(base64.b64encode(decoded) == encoded and not scan.KEYS.search(decoded.decode("utf-8", errors="replace"))
            and (fixture_text or certificate_der(decoded, data)), reason)


def entries(checkout, meta, sha, scratch):
    with beneath(meta, ("objects",), DIR) as objects:
        try:
            with beneath(objects, ("info",), DIR) as info:
                for alternate in ("alternates", "http-alternates"):
                    try:
                        os.stat(alternate, dir_fd=info, follow_symlinks=False)
                    except FileNotFoundError:
                        continue
                    raise Refusal("checkout uses alternate object storage")
        except FileNotFoundError:
            pass
    # Git never enters the candidate worktree or reads its configuration, attributes, refs or hooks.
    # Only the verified local object directory and a copy of the index are inputs to these commands.
    (scratch / "refs").mkdir()
    (scratch / "HEAD").write_text("ref: refs/heads/unused\n", encoding="ascii")
    objects = checkout / ".git/objects"
    require(current_head(meta, scratch, objects) == sha, "checked-out SHA differs from requested revision")
    (scratch / "index").write_bytes(regular(meta, ("index",), MAX_METADATA)[0])
    require(git_metadata(scratch, objects, "cat-file", "-t", sha) == b"commit\n", "requested SHA is not a commit")
    committed = git_metadata(scratch, objects, "ls-tree", "-r", "-z", "--full-tree", sha)
    index = git_metadata(scratch, objects, "ls-files", "--stage", "-t", "-z")
    walls = tier.load_map()
    target = {}
    for entry in committed.split(b"\0")[:-1]:
        metadata, path = entry.decode("utf-8").split("\t", 1)
        if permitted(path, walls, refuse_credentials=True):
            mode, _kind, oid = metadata.split(" ")
            require(path not in target, "duplicate committed path")
            target[path] = mode, oid
            require(len(target) <= MAX_FILES, "checkout path count limit exceeded")
    counted = set()
    for entry in index.split(b"\0")[:-1]:
        metadata, path = entry.decode("utf-8").split("\t", 1)
        if permitted(path, walls, refuse_credentials=True):
            flag, mode, oid, stage = metadata.split(" ")
            require(path not in counted and target.get(path) == (mode, oid) and stage == "0" and flag in {"H", "S"},
                    "index differs from requested revision")
            counted.add(path)
            require(flag == "H", "unexpected sparse skip on a permitted checkout path")
            require(mode in {"100644", "100755"}, "unsupported tracked file kind")
    require(counted == target.keys(), "index differs from requested revision")
    require(target and not tier.twins(target), "checkout inventory is empty or nonportable")
    return target


def add(archive, path, data, mode):
    member = tarfile.TarInfo(path)
    member.mode = mode
    member.size = len(data)
    archive.addfile(member, io.BytesIO(data))


def write_archive(raw, root, selected, args):
    manifest = json.dumps({"schema": "libration-job-input-1", "sha": args.sha, "job": args.job, "group": args.group},
                          separators=(",", ":")).encode("ascii") + b"\n"
    total = 0
    with tarfile.open(fileobj=raw, mode="w", format=tarfile.USTAR_FORMAT) as archive:
        add(archive, "manifest.json", manifest, 0o444)
        for path, (mode, oid) in sorted(selected.items()):
            require(not scan.KEYS.search(path), "credential shape in checkout path")
            try:
                data, actual_mode = regular(root, path.split("/"), MAX_FILE)
            except OSError:
                raise Refusal("unsafe checkout file or missing checkout bytes") from None
            total += len(data)
            require(total <= MAX_SOURCE, "total source size limit exceeded")
            git_blob = hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
            executable = bool(actual_mode & stat.S_IXUSR)
            require(git_blob == oid and executable == (mode == "100755"), "checkout bytes or mode differ from the commit")
            require(not scan.KEYS.search(data.decode("utf-8", errors="replace")), "credential shape in checkout bytes")
            if tier.fold(path).endswith(CERTIFICATE_SUFFIX):
                check_public_certificate(path, data)
            add(archive, f"tree/{path}", data, 0o755 if executable else 0o644)


def require_private_stage(directory_fd):
    info = os.fstat(directory_fd)
    require(info.st_uid == os.geteuid() and stat.S_IMODE(info.st_mode) == 0o700,
            "use a private mode-0700 directory for the output")
    require(sys.platform == "darwin", "cannot verify the output directory's macOS ACL")
    system = ctypes.CDLL("/usr/lib/libSystem.B.dylib", use_errno=True)
    get_acl = system.acl_get_fd_np
    get_acl.argtypes = [ctypes.c_int, ctypes.c_int]
    get_acl.restype = ctypes.c_void_p
    free_acl = system.acl_free
    free_acl.argtypes = [ctypes.c_void_p]
    free_acl.restype = ctypes.c_int
    ctypes.set_errno(0)
    acl = get_acl(directory_fd, ACL_TYPE_EXTENDED)
    if acl:
        free_acl(acl)
        raise Refusal("output staging directory has an extended ACL")
    require(ctypes.get_errno() == errno.ENOENT, "cannot verify the output directory's macOS ACL")


def seal(args):
    out = args.output
    require(args.checkout.is_absolute() and out.is_absolute() and ".." not in out.parts and out.name and
            not out.is_relative_to(args.checkout), "stage the output outside the checkout")
    with directory(args.checkout) as root, beneath(root, (".git",), DIR) as meta, directory(out.parent) as stage:
        require_private_stage(stage)
        with tempfile.TemporaryDirectory(prefix=".metadata-", dir=out.parent) as scratch:
            selected = entries(args.checkout, meta, args.sha, Path(scratch))
        temp = ".input-" + secrets.token_hex(16)
        descriptor = os.open(temp, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=stage)
        try:
            with os.fdopen(descriptor, "w+b") as raw:
                write_archive(raw, root, selected, args)
                raw.flush()
                raw.seek(0)
                digest = hashlib.file_digest(raw, "sha256").hexdigest()
                os.fchmod(raw.fileno(), 0o444)
                os.fsync(raw.fileno())
            try:
                os.link(temp, out.name, src_dir_fd=stage, dst_dir_fd=stage, follow_symlinks=False)
            except FileExistsError:
                raise Refusal("output already exists") from None
        finally:
            os.unlink(temp, dir_fd=stage)
    return digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkout", required=True, type=Path)
    parser.add_argument("--sha", required=True)
    parser.add_argument("--job", required=True, choices=("suite", "fixed"))
    parser.add_argument("--group", type=int, choices=range(1, 9))
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if not re.fullmatch(SHA, args.sha) or ((args.group is not None) != (args.job == "suite")):
        parser.error("use an exact lowercase SHA and specify a group only for a suite job")
    try:
        print(seal(args))
    except Refusal as error:
        print(f"job input: {error}", file=sys.stderr)
        return 1
    except (OSError, ValueError, tarfile.TarError):
        print("job input: cannot safely read the checkout or stage the image", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
