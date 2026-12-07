"""Seal an already approved offline packet. The public entry never starts a service."""

import argparse
import base64
from contextlib import contextmanager
import fcntl
import grp
import gzip
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import pwd
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import zlib


TARGET = Path("/Library/Application Support/LibrationRunner")
ACCOUNT = "libration-ci"
HOME = Path("/Users/libration-ci")
APPLE_PYTHON = Path("/Library/Developer/CommandLineTools/usr/bin/python3")
RUNNER_ARCHIVE = "25a065af409ffa317ab4d5a3b614dd15fc9c40f2172bc1b35a1b1258e919a388"
PYTHON_ARCHIVE = "167ad04069d3c43f087d995336e36b879ec2ad8dfcf99112c034350240d9ecdb"
PYTHON_ARCHIVE_LIMIT = 64 * 1024**2
REGISTRATION = "registration-2.338.2"
CONFIG = "libexec/host-v1/config.json"
RECORDS = (".runner", ".credentials", ".credentials_rsaparams")
PRIVATE = ("app/_diag", "app/_work", "app/_tmp", "state/slot")
RESERVED = {"listener.lock", "state/.registration-import", *PRIVATE, *(f"app/{name}" for name in RECORDS),
            *(f"app/{name}" for name in (".env", ".path", ".runner_migrated", ".credentials_migrated", ".service"))}
MARKER = b"libration-device-incoming-v1\n"
LIMIT = 16 * 1024**2
ASSEMBLY_PATHS = ("runner_archive", "python_archive", "launcher", "image", "output")
FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
DIR = FLAGS | os.O_DIRECTORY


def require(test, message):
    if not test:
        raise ValueError(message)


def digest(value):
    return isinstance(value, str) and re.fullmatch(r"[a-f0-9]{64}", value)


def encoded(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True) + "\n").encode("ascii")


def path_safe(path):
    return (isinstance(path, str) and path.isascii() and 0 < len(path) < 2048 and
            not any(ord(char) < 32 or ord(char) == 127 for char in path) and
            not path.startswith("/") and all(part not in {"", ".", ".."} for part in path.split("/")))


@contextmanager
def directory(path):
    require(path.is_absolute() and ".." not in path.parts, "expected an absolute direct directory")
    fd = os.open("/", DIR)
    try:
        for part in path.parts[1:]:
            next_fd = os.open(part, DIR, dir_fd=fd)
            os.close(fd)
            fd = next_fd
        yield fd
    finally:
        os.close(fd)


@contextmanager
def ordinary(path, max_size=None):
    with directory(path.parent) as parent:
        fd = os.open(path.name, FLAGS, dir_fd=parent)
    with os.fdopen(fd, "rb") as source:
        record = os.fstat(source.fileno())
        require(stat.S_ISREG(record.st_mode) and record.st_nlink == 1 and
                (max_size is None or record.st_size <= max_size), "delivery file is unsafe")
        yield source, record


def file_digest(src):
    sha = hashlib.sha256()
    for chunk in iter(lambda: src.read(1024 * 1024), b""):
        sha.update(chunk)
    return sha.hexdigest()


def tree(root, ignore=(), expected=None):
    result = {}
    for folder, directories, files in os.walk(root, followlinks=False):
        for item in directories + files:
            path = Path(folder, item)
            name = path.relative_to(root).as_posix()
            if name in ignore:
                if item in directories:
                    directories.remove(item)
                continue
            require(expected is None or name in expected, "installed inventory differs")
            info = path.lstat()
            if stat.S_ISDIR(info.st_mode):
                result[name] = ["directory", 0o755]
            elif stat.S_ISLNK(info.st_mode):
                result[name] = ["symlink", os.readlink(path)]
            else:
                with ordinary(path) as (source, _):
                    mode = 0o755 if info.st_mode & 0o111 else 0o644
                    if name.startswith("libexec/host-v1/assets/"):
                        mode = 0o444
                    result[name] = ["file", mode, file_digest(source)]
    return result


def validate_layout(entries, link_roots):
    # Both pinned vendor releases use ASCII names. Restrict these Mac payloads to
    # that alphabet so normalization and case-insensitive filesystem aliases agree.
    require(0 < len(entries) <= 25000 and all(path_safe(name) for name in entries)
            and len({name.lower() for name in entries}) == len(entries), "invalid payload paths")
    for name, item in entries.items():
        path = PurePosixPath(name)
        require(name.lower() not in RESERVED, "payload contains writable state or registration")
        require(all(entries.get(str(parent), [None])[0] == "directory" for parent in path.parents if parent.parts),
                "inventory path has an unsafe ancestor")
        if item[0] != "symlink":
            continue
        root = next((prefix for prefix in link_roots if name.startswith(prefix + "/")), None)
        link = item[1]
        require(root and isinstance(link, str) and link.isascii() and 0 < len(link) < 2048
                and not link.startswith("/") and all(32 <= ord(char) < 127 for char in link),
                "unsafe payload link")
        # Check each directory before consuming the next component, including '..'.
        # The releases link directly to real entries. Indirect links are unsupported.
        current = path.parent
        for part in link.split("/"):
            require(entries.get(str(current), [None])[0] == "directory", "link traverses a non-directory")
            if part == "..":
                require(str(current) != root, "payload link leaves its sealed tree")
                current = current.parent
            elif part not in {"", "."}:
                current = current / part
        require(str(current).startswith(root + "/") and entries.get(str(current), [None])[0] in {"file", "directory"},
                "payload link requires a direct contained target")


def validate_inventory(entries):
    require(isinstance(entries, dict) and 1 <= len(entries) <= 25000, "invalid sealed inventory")
    for item in entries.values():
        require(isinstance(item, list) and len(item) >= 2, "invalid sealed inventory entry")
        require(item == ["directory", 0o755] or (item[0] == "symlink" and len(item) == 2) or
                (item[0] == "file" and len(item) == 3 and item[1] in (0o444, 0o644, 0o755) and digest(item[2])),
                "invalid payload entry")
    validate_layout(entries, ("app", "libexec/host-v1"))


def make_manifest(bundle, approved):
    entries = tree(bundle / "payload")
    validate_inventory(entries)
    raw = encoded({**approved, "schema": "libration-device-v1", "payload": entries})
    require(len(raw) <= LIMIT, "sealed inventory exceeds its bound")
    with (bundle / "bundle.json").open("xb") as output:
        output.write(raw)
    return hashlib.sha256(raw).hexdigest()


def manifest(bundle, pin, uid):
    with ordinary(bundle / "bundle.json", LIMIT) as (source, _):
        data = source.read(LIMIT + 1)
    require(digest(pin) and len(data) <= LIMIT and hashlib.sha256(data).hexdigest() == pin,
            "offline bundle digest differs")
    result = json.loads(data)
    require(result["schema"] == "libration-device-v1" and type(result["runner_uid"]) is int and
            result["runner_uid"] == uid and digest(result["config_sha256"]), "offline bundle identity differs")
    inventory = result["payload"]
    validate_inventory(inventory)
    require(inventory.get(CONFIG) == ["file", 0o644, result["config_sha256"]] and
            all(inventory.get(path) == ["directory", 0o755] for path in ("app", "state")),
            "offline bundle does not bind the immutable configuration")
    return result


def acl(paths, allow_system=False):
    if sys.platform != "darwin":
        return
    for offset in range(0, len(paths), 64):
        output = subprocess.check_output(["/bin/ls", "-lde", *paths[offset:offset + 64]],
                                         text=True, timeout=20, env={"LC_ALL": "C"})
        entries = [line for line in output.splitlines() if re.match(r"^\s*\d+:", line)]
        require(not entries or (allow_system and all(re.fullmatch(r"\s*\d+: group:everyone deny delete\s*", line)
                                                    for line in entries)), "unexpected install ACL")


def checked_ancestors(path, owner):
    with directory(path):
        pass
    chain = [path, *path.parents]
    for parent in chain:
        record = parent.lstat()
        # A private synthetic prefix may be under the system's sticky scratch directory.
        shared = owner != 0 and record.st_uid == 0 and record.st_mode & stat.S_ISVTX
        require(stat.S_ISDIR(record.st_mode) and (shared or (record.st_uid in {0, owner} and
                not record.st_mode & 0o022)), "unsafe install ancestor")
    acl(chain, allow_system=True)


@contextmanager
def install_lock(target, owner):
    checked_ancestors(target.parent, owner)
    lock = target.with_name(".LibrationRunner-install.lock")
    fd = os.open(lock, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        record = os.fstat(fd)
        require(stat.S_ISREG(record.st_mode) and record.st_uid == owner and record.st_nlink == 1 and
                stat.S_IMODE(record.st_mode) == 0o600, "unsafe installation lock")
        acl([lock])
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def copy_verified(src, dest, expected, max_size=8 * 1024**3):
    require(digest(expected), "invalid expected delivery digest")
    sha = hashlib.sha256()
    with ordinary(src, max_size) as (source, record), dest.open("xb") as output:
        left = record.st_size
        while left:
            chunk = source.read(min(left, 1024 * 1024))
            require(chunk, "delivery length changed")
            sha.update(chunk)
            if chunk.count(0) == len(chunk):
                output.seek(len(chunk), os.SEEK_CUR)
            else:
                output.write(chunk)
            left -= len(chunk)
        output.truncate()
        require(not source.read(1) and sha.hexdigest() == expected, "delivery digest differs")
        output.flush()
        os.fsync(output.fileno())


def _read_exact(fileobj, count):
    chunks = []
    remaining = count
    while remaining > 0:
        chunk = fileobj.read(remaining)
        if not chunk:
            raise ValueError("unexpected EOF in extended tar header")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


class _PrefixReader:
    def __init__(self, prefix, underlying):
        self._prefix = memoryview(prefix)
        self._pos = 0
        self._underlying = underlying

    def read(self, size=-1):
        rem = len(self._prefix) - self._pos
        if rem <= 0:
            return self._underlying.read(size)
        if size is None or size < 0:
            head = self._prefix[self._pos:].tobytes()
            self._pos = len(self._prefix)
            return head + self._underlying.read(size)
        take = min(size, rem)
        head = self._prefix[self._pos:self._pos + take].tobytes()
        self._pos += take
        if take < size:
            return head + self._underlying.read(size - take)
        return head

    def tell(self):
        return self._underlying.tell() - (len(self._prefix) - self._pos)

    def __getattr__(self, name):
        return getattr(self._underlying, name)


_PAX_INT_RE = re.compile(rb"0|[1-9][0-9]*")
_PAX_TS_RE = re.compile(rb"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?")
_ALLOWED_PAX_KEYS = frozenset({
    b"path", b"linkpath", b"size", b"uid", b"gid", b"uname", b"gname",
    b"mtime", b"atime", b"ctime", b"hdrcharset", b"LIBARCHIVE.creationtime",
})
_ALLOWED_PAX_XATTR_PREFIXES = (
    b"LIBARCHIVE.xattr.com.apple.",
    b"SCHILY.xattr.com.apple.",
    b"LIBARCHIVE.xattr.user.",
    b"SCHILY.xattr.user.",
)
_ALLOWED_PAX_KEYS_STR = frozenset(k.decode("ascii") for k in _ALLOWED_PAX_KEYS)
_ALLOWED_PAX_XATTR_PREFIXES_STR = tuple(p.decode("ascii") for p in _ALLOWED_PAX_XATTR_PREFIXES)
_PAX_TEXT_KEYS = frozenset({b"path", b"linkpath", b"uname", b"gname"})
_PAX_INT_KEYS = frozenset({b"size", b"uid", b"gid"})
_PAX_TS_KEYS = frozenset({b"mtime", b"atime", b"ctime", b"LIBARCHIVE.creationtime"})
_PAX_INT_MAX = (1 << 63) - 1
_PAX_TS_MAX = float(1 << 62)
_NON_EOF_TAR_ERRORS = (
    tarfile.InvalidHeaderError,
    tarfile.TruncatedHeaderError,
    tarfile.EmptyHeaderError,
    tarfile.SubsequentHeaderError,
)


def _is_allowed_pax_xattr(key):
    return any(key.startswith(prefix) and len(key) > len(prefix) for prefix in _ALLOWED_PAX_XATTR_PREFIXES)


def _is_allowed_pax_xattr_str(key):
    return any(key.startswith(prefix) and len(key) > len(prefix) for prefix in _ALLOWED_PAX_XATTR_PREFIXES_STR)


def _validate_pax_raw(raw, size):
    if not (0 < size <= 1024 * 1024) or any(raw[size:]):
        raise ValueError("malformed PAX header size or padding")
    payload = raw[:size]
    pos = 0
    seen_keys = set()
    while pos < size:
        space = payload.find(b" ", pos)
        if space <= pos:
            raise ValueError("malformed PAX header record length")
        len_bytes = payload[pos:space]
        if not len_bytes.isdigit() or (len(len_bytes) > 1 and len_bytes[0] == ord("0")):
            raise ValueError("malformed PAX header record length")
        rec_len = int(len_bytes)
        if rec_len < 5 or pos + rec_len > size or payload[pos + rec_len - 1] != 0x0A:
            raise ValueError("malformed PAX header record framing")
        kv = payload[space + 1:pos + rec_len - 1]
        key, sep, val = kv.partition(b"=")
        if not key or sep != b"=" or b"\x00" in key:
            raise ValueError("malformed PAX header key")
        is_xattr = _is_allowed_pax_xattr(key)
        if key not in _ALLOWED_PAX_KEYS and not is_xattr:
            raise ValueError("unsupported PAX header key")
        if not is_xattr:
            if key in _PAX_TEXT_KEYS:
                if b"\x00" in val:
                    raise ValueError("embedded NUL in PAX header value")
                try:
                    val.decode("utf-8")
                except UnicodeDecodeError as error:
                    raise ValueError("non-UTF-8 PAX header value") from error
            elif key == b"hdrcharset":
                if val != b"ISO-IR 10646 2000 UTF-8":
                    raise ValueError("unsupported PAX hdrcharset")
            elif key in _PAX_INT_KEYS:
                if not _PAX_INT_RE.fullmatch(val) or int(val) > _PAX_INT_MAX:
                    raise ValueError("malformed PAX numeric header value")
            elif key in _PAX_TS_KEYS:
                if not _PAX_TS_RE.fullmatch(val):
                    raise ValueError("malformed PAX timestamp header value")
                ts_val = float(val)
                if not math.isfinite(ts_val) or ts_val >= _PAX_TS_MAX:
                    raise ValueError("malformed PAX timestamp header value")
        if key in seen_keys:
            raise ValueError("duplicate PAX header key")
        seen_keys.add(key)
        pos += rec_len
    if pos != size:
        raise ValueError("truncated PAX header payload")


def _validate_gnulong_raw(raw, size):
    if not (0 < size <= 65536) or any(raw[size:]):
        raise ValueError("malformed GNU long header size or padding")
    payload = raw[:size]
    if not payload.rstrip(b"\x00") or b"\x00" in payload[:-1]:
        raise ValueError("malformed GNU long header payload")


_ALLOWED_TAR_TYPES = frozenset({
    tarfile.REGTYPE, tarfile.AREGTYPE, tarfile.DIRTYPE, tarfile.SYMTYPE,
    tarfile.XHDTYPE, tarfile.GNUTYPE_LONGNAME, tarfile.GNUTYPE_LONGLINK,
})
_FINAL_TAR_TYPES = frozenset({
    tarfile.REGTYPE, tarfile.AREGTYPE, tarfile.DIRTYPE, tarfile.SYMTYPE,
})
_NON_REGULAR_TAR_TYPES = frozenset({
    tarfile.DIRTYPE, tarfile.SYMTYPE, tarfile.LNKTYPE, tarfile.CHRTYPE, tarfile.BLKTYPE, tarfile.FIFOTYPE,
})
_EXTENDED_TAR_TYPES = frozenset({tarfile.XHDTYPE, tarfile.GNUTYPE_LONGNAME, tarfile.GNUTYPE_LONGLINK})


def _raw_header_ends_with_slash(buf):
    raw_name = buf[0:100].split(b"\x00", 1)[0]
    if buf[257:265] == b"ustar\x0000" and any(buf[345:500]):
        raw_prefix = buf[345:500].split(b"\x00", 1)[0]
        full = (raw_prefix + b"/" + raw_name) if raw_prefix else raw_name
    else:
        full = raw_name
    return full.endswith(b"/")


_OCTAL_REQUIRED_RE = re.compile(rb" *([0-7]+)[\x00 ]*")
_OCTAL_OPTIONAL_RE = re.compile(rb" *[0-7]*[\x00 ]*")


def _check_header_buf(buf):
    if len(buf) == tarfile.BLOCKSIZE and any(buf):
        if buf[257:265] != b"ustar\x0000" and any(buf[345:500]):
            raise ValueError("unexpected USTAR prefix on non-USTAR tar header")
        for start, end in ((100, 108), (108, 116), (116, 124), (124, 136), (136, 148)):
            if not _OCTAL_REQUIRED_RE.fullmatch(buf[start:end]):
                raise ValueError("malformed tar numeric header field")
        m_chksum = _OCTAL_REQUIRED_RE.fullmatch(buf[148:156])
        if not m_chksum:
            raise ValueError("malformed tar checksum field")
        if int(m_chksum.group(1), 8) != sum(buf[:148]) + 8 * 32 + sum(buf[156:512]):
            raise ValueError("invalid tar header checksum")
        for start, end in ((329, 337), (337, 345)):
            if not _OCTAL_OPTIONAL_RE.fullmatch(buf[start:end]):
                raise ValueError("malformed tar device header field")
        typeflag = buf[156:157]
        if typeflag not in _ALLOWED_TAR_TYPES:
            raise ValueError("unsupported tar header type")
        if typeflag == tarfile.AREGTYPE and _raw_header_ends_with_slash(buf):
            raise ValueError("non-directory tar member name ends with '/'")


def _post_frombuf_check(obj, buf):
    if obj.type not in _ALLOWED_TAR_TYPES:
        raise ValueError("unsupported tar header type")
    if obj.size < 0:
        raise ValueError("negative tar member size")
    if obj.type in _NON_REGULAR_TAR_TYPES and obj.size != 0:
        raise ValueError("non-regular tar member has non-zero size")
    obj._raw_name_ends_with_slash = (
        len(buf) == tarfile.BLOCKSIZE and obj.type not in _EXTENDED_TAR_TYPES and _raw_header_ends_with_slash(buf)
    )
    obj._had_gnulong_name = False
    return obj


def _final_member_check(member):
    if member.type not in _FINAL_TAR_TYPES:
        raise ValueError("unsupported tar header type")
    if member.size < 0:
        raise ValueError("negative tar member size")
    if member.type in _NON_REGULAR_TAR_TYPES and member.size != 0:
        raise ValueError("non-regular tar member has non-zero size")
    if member.type != tarfile.DIRTYPE:
        if member.name.endswith("/"):
            raise ValueError("non-directory tar member name ends with '/'")
        if (getattr(member, "_raw_name_ends_with_slash", False) and
                "path" not in member.pax_headers and not getattr(member, "_had_gnulong_name", False)):
            raise ValueError("non-directory tar member name ends with '/'")
    return member


def _verify_tar_eof(archive, max_padding=64 * 1024):
    block = tarfile.BLOCKSIZE
    try:
        archive.fileobj.seek(archive.offset)
        tail = archive.fileobj.read(max_padding + 1)
    except (OSError, zlib.error, gzip.BadGzipFile) as error:
        raise ValueError("corrupt or trailing garbage at end of tar archive") from error
    require(2 * block <= len(tail) <= max_padding and len(tail) % block == 0 and not any(tail),
            "tar archive did not end with valid zero-block padding")


def _canonical_tar_path(name):
    if not isinstance(name, str) or "\x00" in name or name.startswith("/"):
        raise ValueError("unsafe archive path")
    parts = []
    for seg in name.split("/"):
        if seg in {"", "."}:
            continue
        if seg == "..":
            raise ValueError("unsafe archive path traversal")
        parts.append(seg)
    return "/".join(parts)


class _StrictTarInfo(tarfile.TarInfo):
    @classmethod
    def frombuf(cls, buf, encoding, errors):
        _check_header_buf(buf)
        try:
            obj = super().frombuf(buf, encoding, errors)
        except _NON_EOF_TAR_ERRORS as error:
            raise ValueError("invalid or truncated tar header") from error
        return _post_frombuf_check(obj, buf)

    if hasattr(tarfile.TarInfo, "_frombuf"):
        @classmethod
        def _frombuf(cls, buf, encoding, errors, **kwargs):
            _check_header_buf(buf)
            try:
                obj = super()._frombuf(buf, encoding, errors, **kwargs)
            except _NON_EOF_TAR_ERRORS as error:
                raise ValueError("invalid or truncated tar header") from error
            return _post_frombuf_check(obj, buf)

    @classmethod
    def fromtarfile(cls, tarfile_obj):
        depth = getattr(tarfile_obj, "_strict_fromtarfile_depth", 0)
        if depth == 0:
            tarfile_obj._strict_had_gnulong_name = False
            tarfile_obj._strict_gnulong_name_ends_with_slash = False
        tarfile_obj._strict_fromtarfile_depth = depth + 1
        try:
            try:
                member = super().fromtarfile(tarfile_obj)
            except _NON_EOF_TAR_ERRORS as error:
                raise ValueError("invalid or truncated tar header") from error
            if depth == 0:
                if getattr(tarfile_obj, "_strict_had_gnulong_name", False):
                    member._had_gnulong_name = True
                    if getattr(tarfile_obj, "_strict_gnulong_name_ends_with_slash", False) and member.type != tarfile.DIRTYPE:
                        raise ValueError("non-directory GNU longname ends with '/'")
                return _final_member_check(member)
            return member
        finally:
            tarfile_obj._strict_fromtarfile_depth = depth
            if depth == 0:
                tarfile_obj._strict_had_gnulong_name = False
                tarfile_obj._strict_gnulong_name_ends_with_slash = False

    def _proc_pax(self, tarfile_obj):
        if self.type in (tarfile.XGLTYPE, tarfile.SOLARIS_XHDTYPE):
            raise ValueError("unexpected global or Solaris PAX tar header")
        if getattr(tarfile_obj, "_strict_pax_seen", False) or getattr(tarfile_obj, "_strict_gnu_seen", set()):
            raise ValueError("unexpected stacked or mixed extended tar header")
        if not (0 < self.size <= 1024 * 1024):
            raise ValueError("malformed PAX header size")
        raw = _read_exact(tarfile_obj.fileobj, self._block(self.size))
        _validate_pax_raw(raw, self.size)
        underlying = tarfile_obj.fileobj
        tarfile_obj.fileobj = _PrefixReader(raw, underlying)
        tarfile_obj._strict_pax_seen = True
        try:
            try:
                member = super()._proc_pax(tarfile_obj)
            except tarfile.HeaderError as error:
                raise ValueError("invalid or truncated tar header") from error
        finally:
            tarfile_obj._strict_pax_seen = False
            tarfile_obj.fileobj = underlying
        headers = member.pax_headers
        for key, val in headers.items():
            is_xattr = _is_allowed_pax_xattr_str(key)
            if key not in _ALLOWED_PAX_KEYS_STR and not is_xattr:
                raise ValueError("unsupported PAX header key")
            if not is_xattr:
                if key in ("path", "linkpath", "uname", "gname"):
                    if "\x00" in val:
                        raise ValueError("embedded NUL in PAX header value")
                    try:
                        val.encode("utf-8")
                    except UnicodeEncodeError as error:
                        raise ValueError("non-UTF-8 PAX header value") from error
                elif key == "hdrcharset":
                    if val != "ISO-IR 10646 2000 UTF-8":
                        raise ValueError("unsupported PAX hdrcharset")
                elif key in ("size", "uid", "gid"):
                    if not re.fullmatch(r"0|[1-9][0-9]*", val) or int(val) > _PAX_INT_MAX or int(val) != getattr(member, key):
                        raise ValueError(f"unexpected PAX {key} header")
                elif key in ("mtime", "atime", "ctime", "LIBARCHIVE.creationtime"):
                    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.[0-9]+)?", val):
                        raise ValueError(f"unexpected PAX {key} header")
                    ts_val = float(val)
                    if not math.isfinite(ts_val) or ts_val >= _PAX_TS_MAX:
                        raise ValueError(f"unexpected PAX {key} header")
        if "path" in headers:
            pax_path = headers["path"]
            if pax_path.endswith("/") and member.type != tarfile.DIRTYPE:
                raise ValueError("non-directory PAX path ends with '/'")
            valid_path = bool(pax_path) and (
                pax_path == member.name or (member.type == tarfile.DIRTYPE and bool(member.name) and pax_path == member.name + "/")
            )
            if not valid_path:
                raise ValueError("unexpected PAX path header")
        if "linkpath" in headers and (not headers["linkpath"] or headers["linkpath"] != member.linkname):
            raise ValueError("unexpected PAX linkpath header")
        return member

    def _proc_gnulong(self, tarfile_obj):
        seen = getattr(tarfile_obj, "_strict_gnu_seen", set())
        if getattr(tarfile_obj, "_strict_pax_seen", False) or self.type in seen:
            raise ValueError("unexpected mixed or duplicate extended tar header")
        if not (0 < self.size <= 65536):
            raise ValueError("malformed GNU long header size")
        raw = _read_exact(tarfile_obj.fileobj, self._block(self.size))
        _validate_gnulong_raw(raw, self.size)
        raw_long = raw[:self.size].rstrip(b"\x00")
        if self.type == tarfile.GNUTYPE_LONGNAME:
            tarfile_obj._strict_had_gnulong_name = True
            tarfile_obj._strict_gnulong_name_ends_with_slash = raw_long.endswith(b"/")
        underlying = tarfile_obj.fileobj
        tarfile_obj.fileobj = _PrefixReader(raw, underlying)
        tarfile_obj._strict_gnu_seen = seen | {self.type}
        try:
            try:
                member = super()._proc_gnulong(tarfile_obj)
            except tarfile.HeaderError as error:
                raise ValueError("invalid or truncated tar header") from error
        finally:
            tarfile_obj._strict_gnu_seen = seen
            tarfile_obj.fileobj = underlying
        return member

    def _proc_sparse(self, tarfile_obj):
        raise ValueError("unexpected sparse vendor archive entry")


def unpack_vendor(archive, destination, root):
    # Apple Python 3.9 has no tar extraction filter. Validate the complete metadata
    # before bsdtar sees a destination, then re-verify the extracted tree on disk.
    entries = {}
    file_hashes = {}
    total = 0
    with tarfile.open(archive, "r:gz", tarinfo=_StrictTarInfo) as source:
        require(not source.pax_headers, "unexpected global PAX tar header")
        for member in source:
            require(not source.pax_headers, "unexpected global PAX tar header")
            canonical = _canonical_tar_path(member.name)
            if root == "app" and canonical == "" and member.isdir():
                require(member.size == 0, "unexpected vendor directory size")
                continue
            name = member.name.removeprefix("./").rstrip("/")
            require(name == canonical and path_safe(name), "unexpected vendor archive entry")
            if root == "app":
                name = "app/" + name
            total += member.size
            require(len(entries) < 22000 and 0 <= member.size and total <= 1024**3,
                    "release archive inventory exceeds its bound")
            require((name.startswith(root + "/") or (name == root and member.isdir())) and name not in entries,
                    "unexpected vendor archive entry")
            if member.isdir():
                require(member.size == 0, "unexpected vendor directory size")
                entries[name] = ["directory"]
            elif member.isfile():
                extracted = source.extractfile(member)
                require(extracted is not None, "unexpected vendor archive entry")
                with extracted:
                    file_hashes[name] = (member.size, file_digest(extracted))
                entries[name] = ["file"]
            else:
                require(member.issym() and member.size == 0, "unexpected vendor archive entry type")
                entries[name] = ["symlink", member.linkname]
        require(not source.pax_headers, "unexpected global PAX tar header")
        _verify_tar_eof(source)
    for name in list(entries):
        for parent in PurePosixPath(name).parents:
            if parent.parts:
                entries.setdefault(str(parent), ["directory"])
                require(len(entries) <= 25000, "release archive inventory exceeds its bound")
    validate_layout(entries, (root,))
    destination.mkdir(mode=0o700)
    try:
        subprocess.run(["/usr/bin/bsdtar", "-xf", archive, "-C", destination, "--no-same-owner", "--no-same-permissions",
                        "--no-acls", "--no-xattrs", "--no-fflags", "--no-mac-metadata"],
                       env={"LC_ALL": "C"}, check=True, timeout=180)
        expected_keys = set(entries) - ({"app"} if root == "app" else set())
        seen = set()
        extracted_total = 0
        for folder, directories, files in os.walk(destination, followlinks=False):
            for item in directories + files:
                path = Path(folder, item)
                rel = path.relative_to(destination).as_posix()
                key = ("app/" + rel) if root == "app" else rel
                require(path_safe(key) and key.lower() not in RESERVED and key in expected_keys and key not in seen,
                        "extracted vendor tree differs from validated archive")
                seen.add(key)
                info = path.lstat()
                expected = entries[key]
                if expected[0] == "directory":
                    require(stat.S_ISDIR(info.st_mode), "extracted vendor directory differs")
                elif expected[0] == "symlink":
                    require(stat.S_ISLNK(info.st_mode) and os.readlink(path) == expected[1],
                            "extracted vendor symlink differs")
                else:
                    expected_size, expected_sha = file_hashes[key]
                    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size == expected_size,
                            "extracted vendor file differs")
                    extracted_total += info.st_size
                    require(extracted_total <= 1024**3, "extracted vendor inventory exceeds its bound")
                    fd = os.open(path, FLAGS)
                    with os.fdopen(fd, "rb") as data:
                        record = os.fstat(data.fileno())
                        require(stat.S_ISREG(record.st_mode) and record.st_nlink == 1 and
                                record.st_size == expected_size and file_digest(data) == expected_sha,
                                "extracted vendor file differs")
        require(seen == expected_keys and extracted_total == total, "extracted vendor tree is incomplete")
    except Exception:
        shutil.rmtree(destination, ignore_errors=True)
        raise


def unpack_python(archive, destination):
    unpack_vendor(archive, destination, "python")


def unpack_runner(archive, destination):
    unpack_vendor(archive, destination, "app")


ASSEMBLY_ENTRY = """
import sys

runtime, kit = sys.argv[1:3]
if (sys.version_info[:3] != (3, 14, 10) or
        not (sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode) or
        sys.executable != runtime + '/bin/python3.14' or
        any(prefix != runtime for prefix in (sys.prefix, sys.exec_prefix, sys.base_prefix, sys.base_exec_prefix)) or
        any(not path.startswith(runtime + '/') or '..' in path.split('/') for path in sys.path)):
    raise SystemExit('private Python version, prefix or standard library differs')

import pathlib
from compression import zstd
from runpy import run_path

stdlib = pathlib.Path(runtime) / 'lib/python3.14'
if not all(pathlib.Path(module.__file__).resolve().is_relative_to(stdlib) for module in (pathlib, zstd)):
    raise SystemExit('private Python standard library differs')

script = kit + '/prepare.py'
sys.path.append(kit)
sys.argv = [script, 'assemble', kit, *sys.argv[3:]]
run_path(script, run_name='__main__')
"""


def bootstrap_assemble(args, python_pin=PYTHON_ARCHIVE, *, launch=subprocess.run):
    uid = os.geteuid()
    checked_ancestors(args.output.parent, uid)
    parent_info = args.output.parent.lstat()
    require(parent_info.st_uid == uid and stat.S_IMODE(parent_info.st_mode) == 0o700,
            "assembly needs an operator-owned mode-0700 output parent")
    acl([args.output.parent])
    require(not os.path.lexists(args.output), "output already exists")
    with tempfile.TemporaryDirectory(prefix="device-bootstrap-", dir=args.output.parent) as path:
        scratch = Path(path)
        kit = scratch / "kit"
        kit.mkdir(mode=0o700)
        copy_verified(args.kit / "kit.json", kit / "kit.json", args.kit_sha256, LIMIT)
        plan = json.loads((kit / "kit.json").read_bytes())
        require(plan["schema"] == "libration-device-kit-v1", "unexpected protected source kit schema")
        for name in ("apply.py", "prepare.py"):
            projected = base64.b64decode(plan["blobs"][f"road/runner/device-install/{name}"], validate=True)
            copy_verified(args.kit / name, kit / name, hashlib.sha256(projected).hexdigest(), 64 * 1024)
        archive = scratch / "python.tar.gz"
        copy_verified(args.python_archive, archive, python_pin, PYTHON_ARCHIVE_LIMIT)
        unpack_python(archive, scratch / "runtime")
        runtime = scratch / "runtime/python"
        python = runtime / "bin/python3.14"
        with ordinary(python) as (_, info):
            require(info.st_mode & stat.S_IXUSR, "private Python executable is missing or lacks execute permission")
        launch([python, "-I", "-S", "-B", "-c", ASSEMBLY_ENTRY, runtime, kit, args.kit_sha256,
                args.runner_archive, archive, args.launcher, args.image, args.output], cwd=scratch,
               env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"}, check=True)


def verify_installed(root, inventory, owner, gid, uid, runner_gid, *, registered=False):
    require(stat.S_ISDIR(root.lstat().st_mode), "installed prefix is not a direct directory")
    ignored = {"listener.lock", *PRIVATE}
    if registered:
        ignored.update(f"app/{record}" for record in RECORDS)
        ignored.add("state/.registration-import")
    actual = tree(root, ignored, inventory)
    require(actual == inventory, "installed inventory differs")
    for name, item in inventory.items():
        info = (root / name).lstat()
        require(info.st_uid == owner and info.st_gid == gid and
                (item[0] == "symlink" or stat.S_IMODE(info.st_mode) == item[1]), "installed permissions differ")
    metadata = [(root, owner, gid, 0o755, stat.S_ISDIR)]
    metadata += [(root / path, uid, runner_gid, 0o700, stat.S_ISDIR) for path in PRIVATE]
    metadata += [(root / "listener.lock", uid, runner_gid, 0o600, stat.S_ISREG)]
    for path, expected_uid, expected_gid, mode, kind in metadata:
        info = path.lstat()
        require(kind(info.st_mode) and (info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode)) ==
                (expected_uid, expected_gid, mode), "installed private path differs")
    acl([path for path, *_ in metadata] + [root / name for name in inventory])


def clear_pending(pending, owner):
    if not os.path.lexists(pending):
        return
    info = pending.lstat()
    require(stat.S_ISDIR(info.st_mode) and info.st_uid == owner and
            stat.S_IMODE(info.st_mode) == 0o700, "unsafe interrupted installation")
    acl([pending])
    if not any(pending.iterdir()):
        pending.rmdir()
        return
    marker = pending / "install-marker"
    with ordinary(marker, len(MARKER)) as (source, record):
        require(record.st_uid == owner and stat.S_IMODE(record.st_mode) == 0o600 and
                source.read(len(MARKER) + 1) == MARKER, "unrecognized interrupted installation")
    require(shutil.rmtree.avoids_symlink_attacks, "safe pending cleanup unavailable")
    shutil.rmtree(pending)


def install(bundle, pin, target, owner, gid, uid, runner_gid):
    approved = manifest(bundle, pin, uid)
    inventory = approved["payload"]
    with install_lock(target, owner):
        staging = target.with_name(".LibrationRunner-incoming")
        if os.path.lexists(target):
            verify_installed(target, inventory, owner, gid, uid, runner_gid)
            clear_pending(staging, owner)
            return approved["config_sha256"]
        clear_pending(staging, owner)
        staging.mkdir(mode=0o700)
        marker = staging / "install-marker"
        with os.fdopen(os.open(marker, os.O_WRONLY | os.O_EXCL | os.O_CREAT, 0o600), "wb") as output:
            output.write(MARKER)
        pending = staging / "install"
        pending.mkdir(mode=0o700)
        for name in sorted(inventory):
            path = pending / name
            item = inventory[name]
            if item[0] == "symlink":
                path.symlink_to(item[1])
                os.chown(path, owner, gid, follow_symlinks=False)
                continue
            if item[0] == "directory":
                path.mkdir()
            else:
                copy_verified(bundle / "payload" / name, path, item[2])
            os.chown(path, owner, gid)
            path.chmod(item[1])
        for name in PRIVATE + ("listener.lock",):
            path = pending / name
            if name == "listener.lock":
                path.touch(mode=0o600, exist_ok=False)
            else:
                path.mkdir(mode=0o700)
            os.chown(path, uid, runner_gid)
        os.chown(pending, owner, gid)
        pending.chmod(0o755)
        verify_installed(pending, inventory, owner, gid, uid, runner_gid)
        os.rename(pending, target)
        clear_pending(staging, owner)
    return approved["config_sha256"]


def production_account():
    require(os.geteuid() == 0 and sys.flags.isolated and Path(sys.executable) == APPLE_PYTHON and sys.platform == "darwin" and
            platform.machine() == "arm64", "requires the Mac administrator in an isolated Apple Python")
    user = pwd.getpwnam(ACCOUNT)
    groups = os.getgrouplist(ACCOUNT, user.pw_gid)
    require(user.pw_uid >= 501 and Path(user.pw_dir) == HOME and user.pw_gid == grp.getgrnam("staff").gr_gid and
            not {0, grp.getgrnam("admin").gr_gid}.intersection(groups), "unsafe isolated runner account")
    return user.pw_uid, user.pw_gid


def prepare_registration(parent, archive, pin, uid, *, preserve_unregistered=False):
    target = parent / REGISTRATION
    with install_lock(target, uid):
        if os.path.lexists(target):
            require(preserve_unregistered, "registration copy already exists and was preserved")
            info = target.lstat()
            require(stat.S_ISDIR(info.st_mode) and info.st_uid == uid and stat.S_IMODE(info.st_mode) == 0o700 and
                    not any(os.path.lexists(target / name) for name in RECORDS),
                    "existing registration state was preserved for owner recovery")
            backup = Path(tempfile.mkdtemp(prefix=".registration-preserved-", dir=parent))
            os.rename(target, backup / "registration")
        with tempfile.TemporaryDirectory(prefix=".registration-prepare-", dir=parent) as path:
            scratch = Path(path)
            private_archive = scratch / "release.tar.gz"
            copy_verified(archive, private_archive, pin, 512 * 1024**2)
            extracted = scratch / "registration"
            unpack_runner(private_archive, extracted)
            os.rename(extracted, target)


def import_registration(bundle, pin, uid, gid, target=TARGET, home=HOME, owner=0, system_gid=0):
    approved = manifest(bundle, pin, uid)
    registration = home / ".libration-runner" / REGISTRATION
    with install_lock(target, owner):
        verify_installed(target, approved["payload"], owner, system_gid, uid, gid, registered=True)
        for path in (home, registration.parent, registration):
            record = path.lstat()
            require(stat.S_ISDIR(record.st_mode) and record.st_uid == uid and not record.st_mode & 0o022,
                    "unsafe private registration directory")
        acl([home, registration.parent, registration], allow_system=True)
        pending = target / "state" / ".registration-import"
        if not pending.exists():
            pending.mkdir(mode=0o700)
        checked_ancestors(pending, owner)
        require(stat.S_IMODE(pending.stat().st_mode) == 0o700, "unsafe registration import state")
        for name in RECORDS:
            source, dest, temp = registration / name, target / "app" / name, pending / name
            acl([source])
            with ordinary(source, 1024**2) as (data, record):
                require(record.st_uid == uid and stat.S_IMODE(record.st_mode) == 0o600 and record.st_size,
                        "unsafe private registration record")
                content = data.read(1024**2 + 1)
                require(len(content) == record.st_size, "registration record changed during import")
            if os.path.lexists(dest):
                acl([dest])
                with ordinary(dest, 1024**2) as (data, record):
                    require(record.st_uid == uid and record.st_gid == gid and stat.S_IMODE(record.st_mode) == 0o600 and
                            data.read(1024**2 + 1) == content, "existing registration record differs")
                continue
            if os.path.lexists(temp):
                require(stat.S_ISREG(temp.lstat().st_mode), "unsafe interrupted registration import")
                temp.unlink()
            with temp.open("xb") as data:
                data.write(content)
            temp.chmod(0o600)
            os.chown(temp, uid, gid)
            os.rename(temp, dest)
        pending.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="stage", required=True)
    for command in ("apply", "import-registration"):
        privileged = commands.add_parser(command)
        privileged.add_argument("folder", type=Path)
        privileged.add_argument("sha256")
    registration = commands.add_parser("prepare-registration")
    registration.add_argument("--preserve-unregistered", action="store_true")
    assembly = commands.add_parser("bootstrap-assemble")
    assembly.add_argument("kit", type=Path)
    assembly.add_argument("kit_sha256")
    for name in ASSEMBLY_PATHS:
        assembly.add_argument(name, type=Path)
    args = parser.parse_args()
    os.umask(0o077)
    try:
        if args.stage == "bootstrap-assemble":
            require(os.geteuid() != 0 and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
                    and Path(sys.executable) == APPLE_PYTHON and sys.platform == "darwin" and platform.machine() == "arm64",
                    "requires the isolated Apple Python on ARM64 under the physical operator")
            for name in ("kit", *ASSEMBLY_PATHS):
                setattr(args, name, getattr(args, name).absolute())
            bootstrap_assemble(args)
            return
        if args.stage == "prepare-registration":
            user = pwd.getpwuid(os.geteuid())
            require(sys.flags.isolated and user.pw_name == ACCOUNT and Path(user.pw_dir) == HOME,
                    "registration preparation requires the dedicated Mac account")
            parent = HOME / ".libration-runner"
            prepare_registration(parent, parent / "2.338.2/release.tar.gz", RUNNER_ARCHIVE, user.pw_uid,
                                 preserve_unregistered=args.preserve_unregistered)
            return
        uid, gid = production_account()
        if args.stage == "apply":
            pin = install(args.folder.absolute(), args.sha256, TARGET, 0, 0, uid, gid)
            print(f"inactive install configuration SHA-256 {pin}")
        else:
            import_registration(args.folder.absolute(), args.sha256, uid, gid)
            print("Registration state copied. Run the installed verify-registered reader as libration-ci.")
    except KeyboardInterrupt:
        parser.exit(130, "device install interrupted\n")
    except (OSError, ValueError, KeyError, TypeError, tarfile.TarError, subprocess.SubprocessError) as error:
        reason = str(error) if type(error) is ValueError else "missing, invalid or busy prerequisite"
        parser.exit(1, f"device install: {reason}\n")


if __name__ == "__main__":
    main()
