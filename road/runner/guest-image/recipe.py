"""Build the protected one-job ARM64 Linux image from approved input bytes."""

import argparse
import base64
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import posixpath
import re
import shlex
import shutil
import stat
import subprocess
import tarfile
import tempfile
import zlib


HERE = Path(__file__).resolve().parent
DATABASE = "pgvector/pgvector:pg18"
WORKLOAD = "libration-workload:offline"
GIB = 1024**3
ROOT_SIZE = 8 * GIB
ASSETS = {"apt.sources", "python-prefix.tar.gz", "node-prefix.tar.gz", "wheelhouse.tar.gz", "npm-cache.tar.gz",
          "postgres.tar", "apt-debs.tar.gz", "apt-packages.json", *(f"{name}.{kind}.json" for name in ("python", "node", "postgres")
                           for kind in ("index", "arm64"))}
DEPENDENCIES = {"requirements_sha256": "road/requirements.txt", "package_sha256": "web/package.json",
                "package_lock_sha256": "web/package-lock.json"}
RUNTIME_FILES = ("road/runner/guest-workload/supervisor.py", "road/runner/guest-workload/archive_input.py",
                 "road/runner/guest-workload/workload.py", "road/runner/job_input.py", "road/scan.py", "road/tier.py",
                 "road/path_map.toml")
ENGINE = {"containerd.io", "docker-ce", "docker-ce-cli", "docker-ce-rootless-extras"}
SHA = r"[0-9a-f]{64}"
DIGEST = rf"sha256:{SHA}"
COMMIT = r"[0-9a-f]{40}"
MMDEBSTRAP = "/usr/bin/mmdebstrap"
# Executable in Ubuntu Resolute's signed mmdebstrap 1.5.7-3 package.
MMDEBSTRAP_SHA256 = "c8a55d9731e81c00a78db8824854a099adbdb516f83f88b6d546d4d17b03ea1a"
TOOLS = (MMDEBSTRAP, "mke2fs", "e2fsck", "debugfs", "zstd", "git")
BUILD_ENV = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "LC_ALL": "C"}
GIT_ENV = {**BUILD_ENV, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0",
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_NO_REPLACE_OBJECTS": "1"}
COMMON = ("ca-certificates,libbz2-1.0,libexpat1,libffi8,libgdbm6t64,libgdbm-compat4t64,liblzma5,libreadline8t64,"
          "libsqlite3-0,libssl3t64,libuuid1,libzstd1,zlib1g")
PEP440_PUBLIC = (
    r"(?:[0-9]+!)?"
    r"[0-9]+(?:\.[0-9]+)*"
    r"(?:[-_.]?(?:a|b|c|rc|alpha|beta|pre|preview)[-_.]?[0-9]+)?"
    r"(?:(?:-[0-9]+)|(?:[-_.]?(?:post|rev|r)[-_.]?[0-9]+))?"
    r"(?:[-_.]?dev[0-9]+)?"
)
CI_PIN = re.compile(
    rf"([A-Za-z0-9](?:[A-Za-z0-9_.-]*[A-Za-z0-9])?)"
    rf"(?:\[([A-Za-z0-9](?:[A-Za-z0-9_.-]*[A-Za-z0-9])?"
    rf"(?:,[A-Za-z0-9](?:[A-Za-z0-9_.-]*[A-Za-z0-9])?)*)\])?"
    rf"==({PEP440_PUBLIC})",
    re.ASCII | re.IGNORECASE,
)
CI_HASH = re.compile(rf"--hash=sha256:{SHA}", re.ASCII)
FORBIDDEN_APT_FIELDS = frozenset({"trusted", "allow-insecure", "allow-weak", "allow-downgrade-to-insecure"})
CRC24_INIT = 0xB704CE
CRC24_POLY = 0x1864CFB
PGP_PUBLIC_TAGS = frozenset({2, 6, 13, 14, 17})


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


def _validate_pax_raw(raw, size, *, allow_binary_charset=False):
    if not (0 < size <= 1024 * 1024) or any(raw[size:]):
        raise ValueError("malformed PAX header size or padding")
    allowed_charsets = {b"ISO-IR 10646 2000 UTF-8", b"BINARY"} if allow_binary_charset else {b"ISO-IR 10646 2000 UTF-8"}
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
                if val not in allowed_charsets:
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
    tarfile.LNKTYPE, tarfile.CHRTYPE, tarfile.BLKTYPE, tarfile.FIFOTYPE,
    tarfile.XHDTYPE, tarfile.GNUTYPE_LONGNAME, tarfile.GNUTYPE_LONGLINK,
})
_FINAL_TAR_TYPES = frozenset({
    tarfile.REGTYPE, tarfile.AREGTYPE, tarfile.DIRTYPE, tarfile.SYMTYPE,
    tarfile.LNKTYPE, tarfile.CHRTYPE, tarfile.BLKTYPE, tarfile.FIFOTYPE,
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
        if getattr(archive, "stream", False):
            total_rem = 0
            while True:
                chunk = archive.fileobj.read(min(65536, max_padding - block + 1 - total_rem))
                if not chunk:
                    break
                if any(chunk):
                    raise ValueError("unexpected non-zero trailing data in tar archive")
                total_rem += len(chunk)
                if total_rem > max_padding - block:
                    raise ValueError("overlong trailing padding in tar archive")
            total_zero = block + total_rem
            checked(2 * block <= total_zero <= max_padding and total_zero % block == 0,
                    "tar archive did not end with valid zero-block padding")
            return
        archive.fileobj.seek(archive.offset)
        tail = archive.fileobj.read(max_padding + 1)
    except (OSError, zlib.error, gzip.BadGzipFile) as error:
        raise ValueError("corrupt or trailing garbage at end of tar archive") from error
    checked(2 * block <= len(tail) <= max_padding and len(tail) % block == 0 and not any(tail),
            "tar archive did not end with valid zero-block padding")


def _resolve_symlink_target(parent_parts, link_target, symlink_map, *, max_hops=40, allow_escape=False,
                            require_prefix=None, forbidden_prefix=None, forbidden_prefixes=(),
                            forbidden_error="image retains the temporary transfer directory",
                            escape_error="staged symlink escapes archive root"):
    if not isinstance(link_target, str) or not link_target or "\x00" in link_target:
        raise ValueError("unsafe symlink target")
    prefixes = tuple(forbidden_prefixes) + ((forbidden_prefix,) if forbidden_prefix is not None else ())
    if link_target.startswith("/"):
        if require_prefix is not None:
            raise ValueError(escape_error)
        current = ()
    else:
        current = tuple(parent_parts)
    pending = [part for part in link_target.split("/") if part and part != "."]
    hops = 0
    while pending:
        part = pending.pop(0)
        if part == "..":
            if not current:
                if not allow_escape:
                    raise ValueError(escape_error)
                continue
            current = current[:-1]
            if require_prefix is not None and current[:len(require_prefix)] != require_prefix:
                raise ValueError(escape_error)
            continue
        candidate = current + (part,)
        if any(candidate[:len(fp)] == fp for fp in prefixes):
            raise ValueError(forbidden_error)
        if candidate in symlink_map:
            hops += 1
            if hops > max_hops:
                raise ValueError("symlink resolution loop or excessive depth")
            next_target = symlink_map[candidate]
            if next_target.startswith("/"):
                if require_prefix is not None:
                    raise ValueError(escape_error)
                current = ()
            next_parts = [p for p in next_target.split("/") if p and p != "."]
            pending = next_parts + pending
        else:
            current = candidate
    if require_prefix is not None and current[:len(require_prefix)] != require_prefix:
        raise ValueError(escape_error)
    if any(current[:len(fp)] == fp for fp in prefixes):
        raise ValueError(forbidden_error)
    return current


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


def _resolve_tar_members(members, *, forbidden_prefixes=(),
                         forbidden_error="image retains the temporary transfer directory"):
    """Resolve TAR members through active symlinks and hardlinked symlinks in stream order + Pass 2."""
    def check_member_against(member, norm_parts, sym_map):
        if len(norm_parts) > 1:
            resolved_parent = _resolve_symlink_target(
                (),
                "/".join(norm_parts[:-1]),
                sym_map,
                allow_escape=True,
                forbidden_prefixes=forbidden_prefixes,
                forbidden_error=forbidden_error,
            )
        else:
            resolved_parent = ()
        resolved_parts = (resolved_parent + (norm_parts[-1],)) if norm_parts else ()
        if resolved_parts:
            checked(not any(resolved_parts[:len(fp)] == fp for fp in forbidden_prefixes), forbidden_error)
        aliased_symlink = None
        link_target_resolved = None
        link_fully_resolved = None
        link_parts = None
        symlink_resolved = None
        if member.islnk():
            link_raw = member.linkname
            link_norm = posixpath.normpath("/" + link_raw.lstrip("/")).lstrip("/")
            link_parts = () if link_norm in {"", "."} else PurePosixPath(link_norm).parts
            checked(bool(link_parts), "image archive contains empty hardlink target")
            checked(not any(link_parts[:len(fp)] == fp for fp in forbidden_prefixes), forbidden_error)
            link_path = PurePosixPath(link_raw)
            checked(not link_path.is_absolute() and ".." not in link_path.parts and "\x00" not in link_raw,
                    "image archive contains unsafe hardlink target")
            if len(link_parts) > 1:
                link_parent_resolved = _resolve_symlink_target(
                    (),
                    "/".join(link_parts[:-1]),
                    sym_map,
                    allow_escape=True,
                    forbidden_prefixes=forbidden_prefixes,
                    forbidden_error=forbidden_error,
                )
            else:
                link_parent_resolved = ()
            link_target_resolved = link_parent_resolved + (link_parts[-1],)
            checked(not any(link_target_resolved[:len(fp)] == fp for fp in forbidden_prefixes), forbidden_error)
            link_fully_resolved = _resolve_symlink_target(
                (),
                "/".join(link_parts),
                sym_map,
                allow_escape=True,
                forbidden_prefixes=forbidden_prefixes,
                forbidden_error=forbidden_error,
            )
            if link_target_resolved in sym_map:
                aliased_symlink = sym_map[link_target_resolved]
                symlink_resolved = _resolve_symlink_target(
                    resolved_parent,
                    aliased_symlink,
                    sym_map,
                    allow_escape=True,
                    forbidden_prefixes=forbidden_prefixes,
                    forbidden_error=forbidden_error,
                )
        elif member.issym():
            symlink_resolved = _resolve_symlink_target(
                resolved_parent,
                member.linkname,
                sym_map,
                allow_escape=True,
                forbidden_prefixes=forbidden_prefixes,
                forbidden_error=forbidden_error,
            )
        return (resolved_parent, resolved_parts, aliased_symlink, link_target_resolved,
                link_fully_resolved, link_parts, symlink_resolved)

    active_symlinks = {}
    seen_paths = set()
    parsed = []
    for member in members:
        raw = member.name
        normalized = posixpath.normpath("/" + raw.lstrip("/")).lstrip("/")
        norm_parts = () if normalized in {"", "."} else PurePosixPath(normalized).parts
        checked(not any(norm_parts[:len(fp)] == fp for fp in forbidden_prefixes), forbidden_error)
        path = PurePosixPath(raw)
        checked(not path.is_absolute() and ".." not in path.parts and "\x00" not in raw,
                "image archive contains unsafe absolute or traversal path")
        checked(bool(norm_parts) or member.isdir(), "image archive contains unsafe root member")
        (resolved_parent, resolved_parts, aliased_symlink, link_target_resolved,
         link_fully_resolved, link_parts, symlink_resolved) = check_member_against(
            member, norm_parts, active_symlinks
        )
        checked(norm_parts not in active_symlinks and resolved_parts not in active_symlinks,
                "duplicate archive member overwrites symlink")
        if member.issym() or aliased_symlink is not None:
            checked(norm_parts not in seen_paths and resolved_parts not in seen_paths,
                    "symlink member overwrites existing archive entry")
        seen_paths.add(norm_parts)
        seen_paths.add(resolved_parts)
        for prefix_len in range(1, len(resolved_parts)):
            seen_paths.add(resolved_parts[:prefix_len])
        for prefix_len in range(1, len(norm_parts)):
            seen_paths.add(norm_parts[:prefix_len])
        if link_target_resolved is not None:
            seen_paths.add(link_target_resolved)
            for prefix_len in range(1, len(link_target_resolved)):
                seen_paths.add(link_target_resolved[:prefix_len])
        if link_parts is not None:
            seen_paths.add(link_parts)
            for prefix_len in range(1, len(link_parts)):
                seen_paths.add(link_parts[:prefix_len])
        if member.issym():
            active_symlinks[resolved_parts] = member.linkname
        elif aliased_symlink is not None:
            active_symlinks[resolved_parts] = aliased_symlink
        parsed.append((member, norm_parts, resolved_parts, aliased_symlink,
                       link_target_resolved, link_fully_resolved, link_parts, symlink_resolved))

    resolved_records = []
    for (member, norm_parts, pass1_resolved, pass1_aliased,
         _p1_lt, _p1_lfr, _p1_lp, _p1_sr) in parsed:
        (_rp, resolved_parts, aliased_symlink, link_target_resolved,
         link_fully_resolved, link_parts, symlink_resolved) = check_member_against(
            member, norm_parts, active_symlinks
        )
        checked(resolved_parts == pass1_resolved, "archive path shifted after later symlink")
        if aliased_symlink is not None:
            checked(resolved_parts in active_symlinks and active_symlinks[resolved_parts] == aliased_symlink,
                    "hardlink aliases symlink created later in archive")
        resolved_records.append((
            member, norm_parts, resolved_parts, aliased_symlink,
            link_target_resolved, link_fully_resolved, link_parts, symlink_resolved,
        ))
    return resolved_records, active_symlinks


class _GuestTarInfo(tarfile.TarInfo):
    allow_binary_charset = True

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
        _validate_pax_raw(raw, self.size, allow_binary_charset=self.allow_binary_charset)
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
        allowed_charsets = {"ISO-IR 10646 2000 UTF-8", "BINARY"} if self.allow_binary_charset else {"ISO-IR 10646 2000 UTF-8"}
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
                    if val not in allowed_charsets:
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
        raise ValueError("unexpected sparse archive entry")


class _StrictTarInfo(_GuestTarInfo):
    allow_binary_charset = False


def sha(file):
    with file.open("rb") as reader:
        return hashlib.file_digest(reader, "sha256").hexdigest()


def digest(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def checked(condition, text):
    if not condition:
        raise ValueError(text)


def verify_bootstrap(expected):
    executable = Path(MMDEBSTRAP)
    info = executable.lstat()
    checked(stat.S_ISREG(info.st_mode) and stat.S_IMODE(info.st_mode) == 0o755 and
            info.st_uid == 0 and info.st_gid == 0 and sha(executable) == expected,
            "installed Ubuntu mmdebstrap differs from the verified package")


def set_keys(obj, keys):
    return isinstance(obj, dict) and set(obj) == set(keys)


def verify_oci(index_bytes, child_bytes, pins):
    checked(digest(index_bytes) == pins["index"], "OCI index digest differs")
    index, child = json.loads(index_bytes), json.loads(child_bytes)
    choices = [item["digest"] for item in index["manifests"] if
               item.get("platform", {}).get("os") == "linux" and
               item["platform"].get("architecture") == "arm64" and
               item["platform"].get("variant", "v8") == "v8"]
    checked(choices == [pins["arm64"]], "OCI index lacks the approved single Linux ARM64 image")
    checked(digest(child_bytes) == pins["arm64"] and child["config"]["digest"] == pins["id"],
            "OCI child or configuration digest differs")


def tar_member(archive, name, maximum):
    target = _canonical_tar_path(name)
    checked(bool(target), "expected non-empty archive member path")
    seen = set()
    matched = None
    for member in archive.getmembers():
        canonical = _canonical_tar_path(member.name)
        if canonical:
            checked(canonical not in seen, "duplicate canonical archive member path")
            seen.add(canonical)
        if canonical == target:
            checked(matched is None and member.isfile() and 0 < member.size <= maximum,
                    "expected one bounded regular archive member")
            matched = member
    checked(matched is not None, "expected one bounded regular archive member")
    with archive.extractfile(matched) as reader:
        return reader.read()


def archive_id(path, tag):
    with tarfile.open(path, "r:*", tarinfo=_StrictTarInfo) as archive:
        checked(not archive.pax_headers, "unexpected global PAX tar header")
        members = json.loads(tar_member(archive, "manifest.json", 1024 * 1024))
        checked(not archive.pax_headers, "unexpected global PAX tar header")
        checked(len(members) == 1, "expected one Docker archive image")
        entry = members[0]
        tags = entry["RepoTags"]
        checked(tags in ([tag], ["docker.io/" + tag], ["docker.io/library/" + tag]), "Docker archive tag differs")
        config_name = _canonical_tar_path(entry["Config"])
        checked(bool(config_name), "unsafe Docker config path")
        raw = tar_member(archive, config_name, 1024 * 1024)
        _verify_tar_eof(archive)
        config = json.loads(raw)
        checked((config["os"], config["architecture"]) == ("linux", "arm64"), "expected Linux ARM64 Docker archive")
        return digest(raw)


def read_pins(file, expected):
    checked(file.is_file() and not file.is_symlink() and file.stat().st_size <= 65536 and sha(file) == expected,
            "approved manifest digest differs")
    pins = json.loads(file.read_bytes())
    keys = {"version", "recipe_revision", "workload_revision", "dependency_revision", "wheel_lock_revision",
            "apt_snapshot", "kernel_release", "apt_packages", "images", "assets", "database_reference"}
    checked(set_keys(pins, keys) and pins["version"] == 2, "invalid image build manifest")
    checked(all(re.fullmatch(COMMIT, pins[key]) for key in keys if key.endswith("_revision")), "invalid source revision")
    checked(re.fullmatch(r"[0-9]{8}T[0-9]{6}Z", pins["apt_snapshot"]), "expected dated Debian snapshot")
    release = pins["kernel_release"]
    checked(re.fullmatch(r"[0-9][0-9.a-z+~-]+-arm64", release), "expected Debian ARM64 kernel release")
    packages = pins["apt_packages"]
    checked(set_keys(packages, ENGINE | {"linux-image-" + release}) and
            all(re.fullmatch(r"[0-9a-zA-Z.:+~_-]+", version) for version in packages.values()), "unlocked Debian packages")
    for name in ENGINE - {"containerd.io"}:
        version = re.match(r"^(?:\d+:)?(\d+)\.(\d+)\.\d+", packages[name])
        checked(version and tuple(map(int, version.groups())) >= (29, 5), "rootless engine requires Docker 29.5+")
    checked(set_keys(pins["images"], {"python", "node", "postgres"}) and all(
        set_keys(image, {"index", "arm64", "id"}) and all(re.fullmatch(DIGEST, x) for x in image.values())
        for image in pins["images"].values()), "expected approved image descriptors")
    checked(pins["database_reference"] in {DATABASE, DATABASE + "@" + pins["images"]["postgres"]["index"]},
            "database reference differs from the local tag or approved registry index")
    checked(set_keys(pins["assets"], ASSETS) and all(re.fullmatch(SHA, x) for x in pins["assets"].values()),
            "expected approved input file hashes")
    return pins


def parse_deb822_stanzas(text):
    checked(isinstance(text, str) and text.isascii(), "APT sources must be ASCII DEB822 text")
    text = text.replace("\r\n", "\n")
    checked(not any((ord(ch) < 32 and ch not in ("\t", "\n")) or ord(ch) == 127 for ch in text),
            "APT sources contain forbidden control characters")
    stanzas = []
    current = {}
    active_key = None
    for line in text.split("\n"):
        if line == "":
            if current:
                stanzas.append(current)
                current = {}
                active_key = None
            continue
        checked(line.strip() != "", "APT sources contain whitespace-only separator line")
        if line.startswith("#"):
            continue
        if line[0] in (" ", "\t"):
            checked(active_key is not None, "unexpected continuation line in APT sources")
            current[active_key][1].append(line)
            continue
        match = re.fullmatch(r"([A-Za-z][A-Za-z0-9-]*):(.*)", line)
        checked(match, "malformed DEB822 line in APT sources")
        key = match[1].lower()
        checked(key not in current, "duplicate DEB822 field in APT sources")
        current[key] = [match[2].strip(), []]
        active_key = key
    if current:
        stanzas.append(current)
    return stanzas


def _crc24(data):
    crc = CRC24_INIT
    for byte in data:
        crc ^= byte << 16
        for _ in range(8):
            crc <<= 1
            if crc & 0x1000000:
                crc ^= CRC24_POLY
    return crc & 0xFFFFFF


def _pgp_primary_v4_fingerprint(field):
    first, cont_lines = field
    if first != "" or len(cont_lines) < 4:
        return None
    if any(not line.startswith(" ") for line in cont_lines):
        return None
    armor = ["" if line[1:] == "." else line[1:] for line in cont_lines]
    if armor[0] != "-----BEGIN PGP PUBLIC KEY BLOCK-----" or armor[-1] != "-----END PGP PUBLIC KEY BLOCK-----":
        return None
    inner = armor[1:-1]
    if any("-----BEGIN " in line or "-----END " in line for line in inner):
        return None
    try:
        blank = inner.index("")
    except ValueError:
        return None
    for header_line in inner[:blank]:
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9-]*:\s*[^\x00-\x1f\x7f]*", header_line):
            return None
    body_lines = inner[blank + 1:]
    if len(body_lines) < 2 or not re.fullmatch(r"=[A-Za-z0-9+/]{4}", body_lines[-1]):
        return None
    data_lines = body_lines[:-1]
    crc_line = body_lines[-1]
    if any(not re.fullmatch(r"[A-Za-z0-9+/=]+", line) for line in data_lines):
        return None
    try:
        binary = base64.b64decode("".join(data_lines), validate=True)
        expected_crc = int.from_bytes(base64.b64decode(crc_line[1:], validate=True), "big")
    except (ValueError, TypeError):
        return None
    if not binary or _crc24(binary) != expected_crc:
        return None
    pos = 0
    primary_bodies = []
    first_tag = None
    while pos < len(binary):
        hdr = binary[pos]
        if not (hdr & 0x80):
            return None
        pos += 1
        if hdr & 0x40:
            tag = hdr & 0x3F
            if pos >= len(binary):
                return None
            l0 = binary[pos]
            pos += 1
            if l0 < 192:
                pkt_len = l0
            elif l0 <= 223:
                if pos >= len(binary):
                    return None
                pkt_len = ((l0 - 192) << 8) + binary[pos] + 192
                pos += 1
            elif l0 == 255:
                if pos + 4 > len(binary):
                    return None
                pkt_len = int.from_bytes(binary[pos:pos + 4], "big")
                pos += 4
            else:
                return None
        else:
            tag = (hdr >> 2) & 0x0F
            len_type = hdr & 0x03
            if len_type == 0:
                if pos >= len(binary):
                    return None
                pkt_len = binary[pos]
                pos += 1
            elif len_type == 1:
                if pos + 2 > len(binary):
                    return None
                pkt_len = int.from_bytes(binary[pos:pos + 2], "big")
                pos += 2
            elif len_type == 2:
                if pos + 4 > len(binary):
                    return None
                pkt_len = int.from_bytes(binary[pos:pos + 4], "big")
                pos += 4
            else:
                return None
        if tag not in PGP_PUBLIC_TAGS or pos + pkt_len > len(binary):
            return None
        pkt_body = binary[pos:pos + pkt_len]
        pos += pkt_len
        if first_tag is None:
            first_tag = tag
        if tag == 6:
            primary_bodies.append(pkt_body)
    if first_tag != 6 or len(primary_bodies) != 1:
        return None
    key_body = primary_bodies[0]
    if len(key_body) < 6 or key_body[0] != 4 or len(key_body) > 0xFFFF:
        return None
    return hashlib.sha1(b"\x99" + len(key_body).to_bytes(2, "big") + key_body).hexdigest().upper()


def _expected_apt_key_fingerprints():
    selection = json.loads((HERE / "selection.json").read_bytes())
    result = {
        "debian": selection["debian_key_fingerprint"],
        "docker": selection["docker_key_fingerprint"],
    }
    checked(all(isinstance(v, str) and re.fullmatch(r"[0-9A-F]{40}", v) for v in result.values()),
            "invalid pinned APT key fingerprints")
    return result


def verify_apt_sources(source, pins, fingerprints=None):
    stanzas = parse_deb822_stanzas(source)
    error = "expected authenticated Debian snapshot and Docker package sources"
    checked(len(stanzas) == 2, error)
    expected_fprs = _expected_apt_key_fingerprints() if fingerprints is None else fingerprints
    debian_uri = f"https://snapshot.debian.org/archive/debian/{pins['apt_snapshot']}/"
    docker_uri = "https://download.docker.com/linux/debian"

    def single_line_tokens(stanza, key):
        entry = stanza.get(key)
        checked(entry is not None and not entry[1] and entry[0], error)
        return entry[0].split()

    seen = set()
    for stanza in stanzas:
        checked(not FORBIDDEN_APT_FIELDS.intersection(stanza), error)
        uris = single_line_tokens(stanza, "uris")
        checked(len(uris) == 1, error)
        uri = uris[0]
        checked(uri not in seen, error)
        if uri == debian_uri:
            allowed_keys = {"types", "uris", "suites", "components", "architectures", "signed-by", "check-valid-until"}
            checked(set(stanza) <= allowed_keys and "signed-by" in stanza, error)
            checked(single_line_tokens(stanza, "types") == ["deb"] and
                    single_line_tokens(stanza, "suites") == ["trixie"] and
                    single_line_tokens(stanza, "components") == ["main"] and
                    single_line_tokens(stanza, "architectures") == ["arm64"] and
                    ("check-valid-until" not in stanza or single_line_tokens(stanza, "check-valid-until") == ["no"]) and
                    _pgp_primary_v4_fingerprint(stanza["signed-by"]) == expected_fprs["debian"],
                    error)
        elif uri == docker_uri:
            allowed_keys = {"types", "uris", "suites", "components", "architectures", "signed-by"}
            checked(set(stanza) == allowed_keys, error)
            checked(single_line_tokens(stanza, "types") == ["deb"] and
                    single_line_tokens(stanza, "suites") == ["trixie"] and
                    single_line_tokens(stanza, "components") == ["stable"] and
                    single_line_tokens(stanza, "architectures") == ["arm64"] and
                    _pgp_primary_v4_fingerprint(stanza["signed-by"]) == expected_fprs["docker"],
                    error)
        else:
            raise ValueError(error)
        seen.add(uri)
    checked(seen == {debian_uri, docker_uri}, error)


def verify_assets(folder, pins, workload_cli=None):
    total = 0
    for name, wanted in sorted(pins["assets"].items()):
        path = folder / name
        checked(path.is_file() and not path.is_symlink() and 0 < path.stat().st_size <= 2 * GIB and sha(path) == wanted,
                f"approved input digest differs for {name}")
        total += path.stat().st_size
    checked(total <= 3 * GIB, "approved inputs exceed the builder disk budget")
    for name, kind in (("python-prefix.tar.gz", "prefix"), ("node-prefix.tar.gz", "prefix"),
                       ("wheelhouse.tar.gz", "wheels"), ("npm-cache.tar.gz", "npm")):
        verify_payload(folder / name, kind)
    for name, image in pins["images"].items():
        verify_oci((folder / f"{name}.index.json").read_bytes(), (folder / f"{name}.arm64.json").read_bytes(), image)
    source = (folder / "apt.sources").read_text(encoding="ascii")
    verify_apt_sources(source, pins)
    verify_apt_debs(folder, pins["apt_packages"], workload_cli)
    verify_database_seed(folder / "postgres.tar", (folder / "postgres.index.json").read_bytes(),
                         (folder / "postgres.arm64.json").read_bytes(), pins["images"]["postgres"])


def write_layout(layout, descriptor, tag):
    annotation = {"org.opencontainers.image.ref.name": tag, "io.containerd.image.name": tag}
    write_json(layout / "oci-layout", {"imageLayoutVersion": "1.0.0"})
    write_json(layout / "index.json", {"schemaVersion": 2, "manifests": [{**descriptor, "annotations": annotation}]})


def tar_layout(layout, target):
    with tarfile.open(target, "w") as archive:
        for name in ("oci-layout", "index.json", "blobs"):
            archive.add(layout / name, arcname=name)


def verify_database_seed(path, index, child, pins):
    verify_oci(index, child, pins)
    manifest = json.loads(child)
    config = manifest["config"]
    checked(type(config["size"]) is int and 0 < config["size"] <= 1024**2 and 0 < len(manifest["layers"]) <= 32,
            "unsupported database image shape")
    expected = {"blobs/sha256/" + pins["index"][7:]: len(index), "blobs/sha256/" + pins["arm64"][7:]: len(child)}
    for item in (config, *manifest["layers"]):
        checked(re.fullmatch(DIGEST, item["digest"]) and type(item["size"]) is int and 0 < item["size"] <= GIB,
                "invalid database image descriptor")
        blob_name = "blobs/sha256/" + item["digest"][7:]
        checked(blob_name not in expected or expected[blob_name] == item["size"],
                "conflicting database image descriptor size")
        expected[blob_name] = item["size"]
    with tarfile.open(path, "r:", tarinfo=_StrictTarInfo) as archive:
        checked(not archive.pax_headers, "unexpected global PAX tar header")
        members = archive.getmembers()
        checked(not archive.pax_headers, "unexpected global PAX tar header")
        by_name = {}
        dirs = set()
        files = set()
        for member in members:
            checked(member.name not in by_name, "duplicate database OCI archive member")
            by_name[member.name] = member
            if member.isfile():
                files.add(member.name)
            elif member.isdir():
                dirs.add(member.name)
            else:
                raise ValueError("unexpected database OCI archive layout")
        checked(dirs == {"blobs", "blobs/sha256"} and files == {*expected, "oci-layout", "index.json"},
                "unexpected database OCI archive layout")

        def read_entry(name, maximum):
            member = by_name[name]
            checked(member.isfile() and 0 < member.size <= maximum, "expected one bounded regular archive member")
            with archive.extractfile(member) as reader:
                return reader.read()

        layout = json.loads(read_entry("oci-layout", 1024))
        outer = json.loads(read_entry("index.json", 8192))
        tag = "docker.io/" + DATABASE
        checked(layout == {"imageLayoutVersion": "1.0.0"} and outer == {"schemaVersion": 2, "manifests": [{
            "digest": pins["index"], "size": len(index), "mediaType": json.loads(index)["mediaType"],
            "annotations": {"org.opencontainers.image.ref.name": tag, "io.containerd.image.name": tag}}]},
            "database seed does not name the original tagged index")
        for name, size in expected.items():
            member = by_name[name]
            with archive.extractfile(member) as reader:
                checked(member.size == size and hashlib.file_digest(reader, "sha256").hexdigest() == name.rsplit("/", 1)[1],
                        "database seed blob differs from the approved descriptor")
        metadata = json.loads(read_entry("blobs/sha256/" + pins["id"][7:], 1024**2))
        _verify_tar_eof(archive)
        checked((metadata["os"], metadata["architecture"]) == ("linux", "arm64"), "database config is not Linux ARM64")


def verify_apt_debs(folder, packages, workload_cli=None):
    records = json.loads((folder / "apt-packages.json").read_bytes())
    checked(set_keys(records, packages), "expected the signed package records")
    remaining = {name + ".deb": name for name in packages}
    with tarfile.open(folder / "apt-debs.tar.gz", "r:gz", tarinfo=_StrictTarInfo) as archive:
        checked(not archive.pax_headers, "unexpected global PAX tar header")
        for member in archive:
            checked(not archive.pax_headers, "unexpected global PAX tar header")
            checked(member.name in remaining and member.isfile() and 0 < member.size <= GIB,
                    "unexpected signed package archive member")
            name = remaining.pop(member.name)
            record = records[name]
            checked(set_keys(record, {"version", "filename", "sha256"}) and
                    record["version"] == packages[name], "signed package version differs")
            with archive.extractfile(member) as file:
                if name == "docker-ce-cli" and workload_cli is not None:
                    with workload_cli.open("xb") as cli:
                        shutil.copyfileobj(file, cli)
                    actual = sha(workload_cli)
                else:
                    actual = hashlib.file_digest(file, "sha256").hexdigest()
                checked(actual == record["sha256"], "signed package payload digest differs")
        checked(not archive.pax_headers, "unexpected global PAX tar header")
        _verify_tar_eof(archive)
    checked(not remaining, "signed package archive is incomplete")


def verify_payload(file, kind):
    names, links, symlink_map = set(), set(), {}
    with tarfile.open(file, "r:gz", tarinfo=_StrictTarInfo) as archive:
        checked(not archive.pax_headers, "unexpected global PAX tar header")
        for member in archive:
            checked(not archive.pax_headers, "unexpected global PAX tar header")
            path = PurePosixPath(member.name)
            if not path.parts and member.isdir():
                continue
            checked(path.parts and not path.is_absolute() and ".." not in path.parts and path not in names,
                    "unsafe staged archive path")
            if kind == "prefix":
                in_prefix = path.parts[:2] == ("usr", "local")
                checked(in_prefix or (path.as_posix() == "usr" and member.isdir()), "unexpected toolchain prefix")
                if member.issym():
                    checked(bool(member.linkname) and not member.linkname.startswith("/"),
                            "staged toolchain link leaves its prefix")
                    links.add(path)
                    symlink_map[path.parts] = member.linkname
                else:
                    checked(not member.mode & 0o7022, "unsafe toolchain prefix permissions")
            elif kind == "npm":
                checked(path.parts[0] == "_cacache", "unexpected npm cache member")
            else:
                checked(len(path.parts) == 1 and path.suffix == ".whl" and member.isfile(), "expected loose wheel files")
            checked(member.isdir() or member.isfile() or path in links, "unsupported staged archive member type")
            names.add(path)
        checked(not archive.pax_headers, "unexpected global PAX tar header")
        _verify_tar_eof(archive)
    if kind == "prefix":
        for link_parts, link_target in symlink_map.items():
            _resolve_symlink_target(
                link_parts[:-1],
                link_target,
                symlink_map,
                allow_escape=False,
                require_prefix=("usr", "local"),
                escape_error="staged toolchain link leaves its prefix",
            )
    checked(names and not any(any(parent in links for parent in path.parents) for path in names),
            "staged archive writes through a symlink or is empty")


def canonical_package(name):
    return re.sub(r"[-_.]+", "-", name).lower()


def verify_ci_lock(direct, lock):
    def requirements(contents):
        for bom in (b"\xef\xbb\xbf", b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff", b"\xff\xfe", b"\xfe\xff"):
            checked(not contents.startswith(bom), "BOM is forbidden in CI dependency input")
        checked(all(byte in (10, 13) or 32 <= byte <= 126 for byte in contents),
                "non-ASCII or control byte in CI dependency input")
        raw_text = contents.decode("ascii")
        checked(not re.search(r"\r(?!\n)", raw_text), "bare CR is forbidden in CI dependency input")
        text = raw_text.replace("\r\n", "\n")
        for raw_line in text.split("\n")[:2]:
            checked(not re.search(r"coding[:=]\s*[-\w.]+", raw_line, re.IGNORECASE),
                    "PEP 263 coding cookie is forbidden in CI dependency input")
        logical = []
        current = []
        for raw_line in text.split("\n"):
            if raw_line.lstrip(" ").startswith("#"):
                # Real pip never continues a comment across '\' and ends any active continuation.
                if current:
                    logical.append("".join(current))
                    current = []
                continue
            if raw_line.endswith("\\"):
                checked(not raw_line.endswith("\\\\"), "ambiguous backslash continuation in CI dependency input")
                checked(not re.search(r"(?:^| +)#", raw_line), "inline comment cannot continue across backslash")
                current.append(raw_line[:-1])
                continue
            current.append(raw_line)
            logical.append("".join(current))
            current = []
        checked(not current, "dangling backslash continuation in CI dependency input")
        result = []
        for line in logical:
            cleaned = re.sub(r"(?:^| +)#.*$", "", line).strip(" ")
            if not cleaned:
                continue
            checked(cleaned.isascii() and "$" not in cleaned,
                    "non-ASCII or environment variable syntax is forbidden in CI dependency input")
            result.append(cleaned)
        return result

    allowed_options = {"--require-hashes", "--only-binary=:all:"}

    def read(contents):
        entries, options = {}, set()
        for line in requirements(contents):
            words = [word for word in line.split(" ") if word]
            if words[0].startswith("-"):
                checked(len(words) == 1 and words[0] in allowed_options and words[0] not in options,
                        "unexpected CI lock option")
                options.add(words[0])
                continue
            match = CI_PIN.fullmatch(words[0])
            checked(match, "expected exact CI dependency versions")
            name, raw_extras, version = canonical_package(match[1]), match[2], match[3]
            if raw_extras is not None:
                norm_extras = [canonical_package(extra) for extra in raw_extras.split(",")]
                checked(len(norm_extras) == len(set(norm_extras)), "duplicate CI dependency extra")
                extras = frozenset(norm_extras)
            else:
                extras = frozenset()
            checked(name not in entries, "duplicate CI dependency")
            checked(all(CI_HASH.fullmatch(word) for word in words[1:]),
                    "expected one version and wheel hashes for every locked CI dependency")
            entries[name] = (extras, version, frozenset(words[1:]))
        checked(entries, "CI dependency input is empty")
        return entries, options

    selected, lock_options = read(lock)
    candidate, candidate_options = read(direct)
    checked(all(hashes for _, _, hashes in selected.values()), "expected wheel hashes for every locked CI dependency")
    if candidate_options or any(hashes for _, _, hashes in candidate.values()):
        checked(candidate == selected and candidate_options == lock_options, "CI lock changes candidate hashes or options")
    else:
        checked(all(name in selected and selected[name][:2] == (extras, version)
                    for name, (extras, version, _) in candidate.items()),
                "CI lock changes the candidate versions")


def git(repo, *args, env=GIT_ENV):
    return subprocess.check_output(["git", "-c", "core.fsmonitor=false", "-C", repo, *args], env=env)


def require_clean_builder(repo):
    scope = ("--", "road/runner/guest-image")
    tracked = git(repo, "-c", "core.fileMode=true", "status", "--porcelain", "--untracked-files=no", *scope)
    # Only the projected .gitignore rules can exempt new files, independently
    # of an operator's global excludes, .git/info/exclude or status preferences.
    untracked = git(repo, "ls-files", "--others", "--exclude-per-directory=.gitignore", *scope)
    checked(not tracked and not untracked, "protected builder must be clean")


def git_bytes(repo, ref, path):
    return git(repo, "show", f"{ref}:{path}")


def install_bytes(root, name, data, mode=0o644, *, image_overlay=False):
    path = root / name
    if image_overlay:
        # cp -a carries these directories into the image, including its root.
        for parent in reversed(Path(name).parents):
            directory = root / parent
            directory.mkdir(mode=0o755, parents=True, exist_ok=True)
            checked(stat.S_ISDIR(directory.lstat().st_mode), "image overlay ancestor must be a direct directory")
            directory.chmod(0o755)
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    path.chmod(mode)


def stage_boot(root):
    for name in ("libration-job.service", "libration-docker.service", "boot-job.sh"):
        target = {"libration-job.service": "etc/systemd/system/libration-job.service",
                  "libration-docker.service": "etc/systemd/user/libration-docker.service",
                  "boot-job.sh": "usr/local/libexec/libration-boot-job"}[name]
        install_bytes(root, target, (HERE / name).read_bytes(), 0o755 if name.endswith(".sh") else 0o644,
                      image_overlay=True)
    install_bytes(root, "etc/udev/rules.d/99-libration-block.rules",
                  b'SUBSYSTEM=="block", KERNEL=="vd[abc]", OWNER:="root", GROUP:="root", MODE:="0600"\n', image_overlay=True)
    install_bytes(root, "etc/systemd/system/user@.service.d/delegate.conf",
                  b"[Service]\nDelegate=cpu cpuset io memory pids\n", image_overlay=True)


def prepare(repo, stage, pins):
    actual = git(repo, "rev-parse", "HEAD").decode().strip()
    checked(actual == pins["recipe_revision"], "checkout does not match the approved recipe revision")
    require_clean_builder(repo)
    for name in RUNTIME_FILES:
        contents = git_bytes(repo, pins["workload_revision"], name)
        install_bytes(stage / "guest", "opt/libration/" + name, contents, image_overlay=True)
        if name.endswith("/workload.py"):
            install_bytes(stage / "workload", "opt/libration/" + name, contents, image_overlay=True)
    files = {key: git_bytes(repo, pins["dependency_revision"], name) for key, name in DEPENDENCIES.items()}
    lock = git_bytes(repo, pins["wheel_lock_revision"], "road/requirements.txt")
    verify_ci_lock(files["requirements_sha256"], lock)
    install_bytes(stage / "build", "requirements.hash.txt", lock)
    for key in ("package_sha256", "package_lock_sha256"):
        install_bytes(stage / "build", DEPENDENCIES[key], files[key])
    stage_boot(stage / "guest")
    return {key: digest(data)[7:] for key, data in files.items()}, digest(lock)[7:]


def run(*args, **kwargs):
    return subprocess.run(args, check=True, env=BUILD_ENV, **kwargs)


def populate_ext4(archive_path, disk, execute, *options):
    # libarchive may normalize a PAX or USTAR/GNU name or link target while converting from UTF-8.
    # Require the producer's per-member binary marker before importing any non-ASCII bytes.
    with tarfile.open(archive_path, "r:", tarinfo=_GuestTarInfo) as archive:
        checked(not archive.pax_headers, "global PAX headers are forbidden in guest archives")
        for member in archive:
            checked(not archive.pax_headers, "global PAX headers are forbidden in guest archives")
            checked(member.isreg() or member.isdir() or member.islnk() or member.issym() or member.isdev(),
                    "unsupported guest archive member type")
            headers = member.pax_headers
            if (not member.name.isascii() or not member.linkname.isascii() or
                    any(not headers.get(key, "").isascii() for key in ("path", "linkpath", "GNU.sparse.name"))):
                checked(headers.get("hdrcharset") == "BINARY" and "hdrcharset" not in archive.pax_headers,
                        "non-ASCII guest path or link target lacks a per-member binary PAX header")
        checked(not archive.pax_headers, "global PAX headers are forbidden in guest archives")
        # The pinned GNU tar and Python preflight writer terminate with two zero blocks, then
        # pad to a 20-block record. Read one extra block to detect an overlong tail in bounded I/O.
        archive.fileobj.seek(archive.offset)
        block = tarfile.BLOCKSIZE
        padding = archive.fileobj.read(tarfile.RECORDSIZE + 2 * block)
        checked(2 * block <= len(padding) <= tarfile.RECORDSIZE + block and len(padding) % block == 0
                and not any(padding), "guest archive did not end with single-volume zero padding")
    execute("/usr/bin/env", "LC_ALL=C.UTF-8", "mke2fs", "-t", "ext4", "-F", "-q",
            *options, "-d", archive_path, disk)


def filesystem_preflight(stage, execute=run):
    """Prove that byte-distinct guest names keep their own contents and identity."""
    files = {"caf\u00e9.txt": b"fictional swan\n", "cafe\u0301.txt": b"fictional wren\n"}
    archive_path = stage / "preflight.tar"
    with tarfile.open(archive_path, "w", format=tarfile.PAX_FORMAT) as archive:
        for name, contents in files.items():
            member = tarfile.TarInfo(name)
            member.pax_headers["hdrcharset"] = "BINARY"
            member.uid = member.gid = 1000
            member.mode = 0o600
            member.size = len(contents)
            archive.addfile(member, io.BytesIO(contents))
    disk = stage / "preflight.raw"
    with disk.open("xb") as file:
        file.truncate(16 * 1024**2)
    populate_ext4(archive_path, disk, execute)
    for name, contents in files.items():
        info = execute("debugfs", "-R", f"stat /{name}", disk, text=True, capture_output=True).stdout
        checked(re.search(r"\bUser:\s+1000\s+Group:\s+1000\b", info) and re.search(r"\bMode:\s+0600\b", info),
                "builder ext4 tool did not preserve the guest file identity")
        data = execute("debugfs", "-R", f"cat /{name}", disk, capture_output=True).stdout
        checked(data == contents, "builder ext4 tool changed a guest filename or its contents")
    execute("e2fsck", "-fn", disk)
    archive_path.unlink()
    disk.unlink()


def build_root(kind, stage, inputs, output, pins, execute):
    extra = ("bash,git,openssl,perl,findutils,procps,tar,gzip,util-linux,libatomic1" if kind == "workload" else
             "git,procps,systemd-sysv,udev,dbus-user-session,uidmap,initramfs-tools,busybox,kmod,iproute2,slirp4netns,iptables,e2fsprogs")
    include = ",".join((COMMON, extra))
    transfer = "/var/tmp/libration-transfer"
    sources = [HERE / "build-root.sh", stage / kind, inputs / "python-prefix.tar.gz"]
    if kind == "workload":
        sources += [stage / "docker-ce-cli.deb", stage / "build", inputs / "node-prefix.tar.gz",
                    inputs / "wheelhouse.tar.gz", inputs / "npm-cache.tar.gz"]
    else:
        checked(kind == "guest", "unknown image root")
        sources += [inputs / "apt-debs.tar.gz", inputs / "postgres.tar", inputs / "postgres.arm64.json",
                    stage / "seed/workload.json", stage / "seed/workload.tar"]
    # copy-in's original-user listener can read private build directories. The mapped
    # worker receives only the named inputs and never needs to traverse their parents.
    copy_in = shlex.join(["copy-in", *map(str, sources), transfer])
    # The ordinary hook inherits mmdebstrap's parent-side transfer capability. Close
    # that descriptor before entering the target or executing any package program.
    enter = shlex.join(["/usr/bin/python3", "-I", "-S", "-c",
                        'import os, sys; os.close(int(os.environ["MMDEBSTRAP_HOOKSOCK"])); '
                        'os.execvp("chroot", ["chroot", *sys.argv[1:]])'])
    customize = shlex.join(["/usr/bin/env", "-i", "HOME=/root", "PATH=/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin",
                            "LC_ALL=C", "/bin/sh", transfer + "/build-root.sh", kind, pins["kernel_release"]])
    # GNU tar writes the final guest archive. Ask it to label its pathname bytes at the source.
    prefix = ("/usr/bin/env", "TAR_OPTIONS=--pax-option=hdrcharset:=BINARY") if kind == "guest" else ()
    execute(*prefix, MMDEBSTRAP, "--mode=unshare", "--architectures=arm64", "--variant=minbase", "--format=tar",
        '--aptopt=Acquire::AllowInsecureRepositories "false"', '--aptopt=APT::Get::AllowUnauthenticated "false"',
        f"--include={include}", f'--customize-hook=mkdir -m 0700 "$1{transfer}"', f"--customize-hook={copy_in}",
        f'--customize-hook={enter} "$1" {customize}', f'--customize-hook=rm -r "$1{transfer}"',
        "trixie", output, inputs / "apt.sources")


def add_workload_mount_target(layer):
    # mmdebstrap cleans /run after customization. Add the empty bind target to
    # the finished tar, before hashing the layer, without retaining runtime state.
    error = "expected clean workload directories for the private-socket mount target"
    protected_prefixes = (("run",), ("var", "run"))
    protected_whiteouts = frozenset({
        (".wh.run",), (".wh.var",), (".wh..wh..opq",),
        ("var", ".wh.run"), ("var", ".wh..wh..opq"),
    })

    def touches_protected(parts):
        return bool(parts) and any(parts[:len(prefix)] == prefix for prefix in protected_prefixes)

    with tarfile.open(layer, "a:", tarinfo=_StrictTarInfo) as archive:
        checked(not archive.pax_headers, "unexpected global PAX tar header")
        members = archive.getmembers()
        checked(not archive.pax_headers, "unexpected global PAX tar header")
        _verify_tar_eof(archive)
        try:
            resolved_records, _active_symlinks = _resolve_tar_members(members)
        except ValueError as err:
            raise ValueError(error) from err
        seen = set()
        for (member, norm_parts, resolved_parts, aliased_symlink,
             link_target_resolved, link_fully_resolved, link_parts, symlink_resolved) in resolved_records:
            checked(norm_parts not in protected_whiteouts and resolved_parts not in protected_whiteouts, error)
            if member.islnk():
                checked(
                    not touches_protected(link_parts)
                    and not touches_protected(link_target_resolved)
                    and not touches_protected(link_fully_resolved)
                    and link_parts != ("var",)
                    and link_target_resolved != ("var",)
                    and link_fully_resolved != ("var",),
                    error,
                )
                if aliased_symlink is not None:
                    checked(not touches_protected(symlink_resolved), error)
            if member.issym() and touches_protected(symlink_resolved):
                canonical_var_run = (
                    norm_parts == ("var", "run")
                    and resolved_parts == ("var", "run")
                    and member.linkname in {"/run", "../run"}
                )
                canonical_var_lock = (
                    norm_parts == ("var", "lock")
                    and resolved_parts == ("var", "lock")
                    and member.linkname in {"/run/lock", "../run/lock"}
                )
                checked(canonical_var_run or canonical_var_lock, error)
            if (norm_parts in {(), ("var",)} or resolved_parts in {(), ("var",)}
                    or touches_protected(norm_parts) or touches_protected(resolved_parts)):
                checked(norm_parts == resolved_parts and resolved_parts not in seen, error)
                seen.add(resolved_parts)
                if resolved_parts == ("var", "run"):
                    checked(member.issym() and member.linkname in {"/run", "../run"}, error)
                else:
                    checked(resolved_parts in {(), ("var",), ("run",), ("run", "lock")} and member.isdir(), error)
        archive.fileobj.seek(archive.offset)
        checked({("run",), ("var",), ("var", "run")} <= seen, error)
        target = tarfile.TarInfo("run/docker.sock")
        target.uid = target.gid = 0
        target.mode = 0o644
        archive.addfile(target)


def workload_archive(layer, stage, output):
    add_workload_mount_target(layer)
    layout = stage / "workload-oci"
    blobs = layout / "blobs" / "sha256"
    blobs.mkdir(parents=True)
    with layer.open("rb") as source, (layout / "compressed").open("wb") as raw:
        with gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0, compresslevel=3) as encoded:
            shutil.copyfileobj(source, encoded)
    compressed = layout / "compressed"
    compressed_hash = sha(compressed)
    compressed.rename(blobs / compressed_hash)

    def blob(data, media_type):
        raw = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
        ident = digest(raw)
        (blobs / ident[7:]).write_bytes(raw)
        return {"mediaType": media_type, "digest": ident, "size": len(raw)}

    config = blob({"architecture": "arm64", "os": "linux", "config": {},
                   "rootfs": {"type": "layers", "diff_ids": ["sha256:" + sha(layer)]}},
                  "application/vnd.oci.image.config.v1+json")
    media = "application/vnd.oci.image.manifest.v1+json"
    manifest = blob({"schemaVersion": 2, "mediaType": media, "config": config,
                     "layers": [{"mediaType": "application/vnd.oci.image.layer.v1.tar+gzip",
                                 "digest": "sha256:" + compressed_hash, "size": (blobs / compressed_hash).stat().st_size}]}, media)
    write_layout(layout, manifest, "docker.io/library/" + WORKLOAD)
    tar_layout(layout, output)
    return manifest["digest"], config["digest"]


def kernel_image(contents):
    if contents.startswith(b"\x1f\x8b"):
        with gzip.GzipFile(fileobj=io.BytesIO(contents)) as compressed:
            contents = compressed.read(256 * 1024**2 + 1)
    checked(contents[56:60] == b"ARM\x64" and len(contents) <= 256 * 1024**2, "expected direct-boot ARM64 Linux Image")
    return contents


def verify_root_transfer_removed(archive):
    checked(not archive.pax_headers, "unexpected global PAX tar header")
    members = archive.getmembers()
    checked(not archive.pax_headers, "unexpected global PAX tar header")
    _verify_tar_eof(archive)
    _resolve_tar_members(
        members,
        forbidden_prefixes=(("var", "tmp", "libration-transfer"),),
        forbidden_error="image retains the temporary transfer directory",
    )


def artifact(stage, inputs, output, pins, dependencies, lock, execute):
    workload = stage / "workload.tar"
    guest = stage / "guest.tar"
    build_root("workload", stage, inputs, workload, pins, execute)
    with tarfile.open(workload, tarinfo=_StrictTarInfo) as archive:
        verify_root_transfer_removed(archive)
        workload_versions = json.loads(tar_member(archive, "opt/libration/build-evidence.json", 1024 * 1024))
    (stage / "seed").mkdir()
    image_id, workload_config = workload_archive(workload, stage, stage / "seed/workload.tar")
    workload.unlink()
    shutil.rmtree(stage / "workload-oci")
    write_json(stage / "seed/workload.json", {**dependencies, "workload_image": image_id,
                                             "database_reference": pins["database_reference"],
                                             "database_manifest": pins["images"]["postgres"]["arm64"],
                                             "database_image": pins["images"]["postgres"]["id"]})
    build_root("guest", stage, inputs, guest, pins, execute)
    release = pins["kernel_release"]
    with tarfile.open(guest, tarinfo=_GuestTarInfo) as archive:
        verify_root_transfer_removed(archive)
        kernel = kernel_image(tar_member(archive, "boot/vmlinuz-" + release, 256 * 1024**2))
        initrd = tar_member(archive, "boot/libration-initrd.img", 256 * 1024**2)
        guest_versions = json.loads(tar_member(archive, "opt/libration/build-evidence.json", 1024 * 1024))
    for name, version in pins["apt_packages"].items():
        checked(f"{name}={version}" in guest_versions["packages"], "unpacked guest package version differs")
    checked("docker-ce-cli=" + pins["apt_packages"]["docker-ce-cli"] in workload_versions["packages"],
            "unpacked workload engine client version differs")
    output.mkdir(mode=0o700)
    (output / "kernel.img").write_bytes(kernel)
    (output / "initrd.img").write_bytes(initrd)
    root = stage / "root.raw"
    with root.open("xb") as file:
        file.truncate(ROOT_SIZE)
    populate_ext4(guest, root, execute, "-L", "LIBRATION", "-m", "1")
    execute("e2fsck", "-fn", root)
    for binary in ("newuidmap", "newgidmap"):
        details = execute("debugfs", "-R", f"stat /usr/bin/{binary}", root, text=True, capture_output=True).stdout
        checked(re.search(r"\bUser:\s+0\s+Group:\s+0\b", details) and re.search(r"\bMode:\s+04[0-7]{3}\b", details),
                "rootless UID/GID helper ownership or setuid bit is absent")
    assets = {name: sha(output / name) for name in ("kernel.img", "initrd.img")}
    assets["root.raw"] = sha(root)
    packed = output / "root.raw.zst"
    execute("zstd", "-T2", "-8", root, "-o", packed)
    checks = {name: sha(output / name) for name in ("kernel.img", "initrd.img", "root.raw.zst")}
    checked(sum((output / name).stat().st_size for name in checks) <= 3 * GIB, "compressed image exceeds its transfer budget")
    tools = {Path(name).name: execute(name, flag, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout.strip()
             for name, flag in ((MMDEBSTRAP, "--version"), ("mke2fs", "-V"), ("zstd", "--version"))}
    write_json(output / "build.json", {"pins": pins, "source_lock_sha256": lock, "dependencies": dependencies,
                                       "workload_image_id": image_id, "workload_config_id": workload_config,
                                       "assets": assets, "transfer": checks, "workload_versions": workload_versions,
                                       "guest_versions": guest_versions, "uncompressed_root_bytes": ROOT_SIZE,
                                       "builder_tools": tools})
    for file in output.iterdir():
        file.chmod(0o444)


def build(repo, inputs, approved_digest, output, execute=run):
    checked(platform.system() == "Linux" and platform.machine() == "aarch64" and os.geteuid() != 0,
            "build requires unprivileged native ARM64 Linux")
    if execute is run:
        checked(all(shutil.which(tool, path=BUILD_ENV["PATH"]) for tool in TOOLS), "native builder tools are unavailable")
        verify_bootstrap(MMDEBSTRAP_SHA256)
    checked(not output.exists() and not output.is_symlink() and shutil.disk_usage(output.parent).free >= 8 * GIB,
            "build needs a fresh output path and 8 GiB of free builder disk")
    pins = read_pins(inputs / "pins.json", approved_digest)
    with tempfile.TemporaryDirectory(prefix="guest-image-", dir=output.parent) as scratch:
        stage = Path(scratch)
        verify_assets(inputs, pins, stage / "docker-ce-cli.deb")
        dependencies, lock = prepare(repo, stage, pins)
        filesystem_preflight(stage, execute)
        pending = stage / "deliverable"
        artifact(stage, inputs, pending, pins, dependencies, lock, execute)
        pending.rename(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("validate-inputs", "build"))
    parser.add_argument("repo", type=Path)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("pins_sha256")
    parser.add_argument("output", type=Path, nargs="?")
    args = parser.parse_args()
    try:
        if args.mode == "build":
            checked(args.output, "build requires an output path")
            build(args.repo.resolve(), args.inputs.resolve(), args.pins_sha256, args.output.absolute())
        else:
            checked(args.output is None, "validation does not produce a disk image")
            pins = read_pins(args.inputs / "pins.json", args.pins_sha256)
            verify_assets(args.inputs, pins)
            with tempfile.TemporaryDirectory() as scratch:
                dependencies, lock = prepare(args.repo, Path(scratch), pins)
            print(json.dumps({"dependencies": dependencies, "wheel_lock_sha256": lock}, sort_keys=True))
    except (OSError, TypeError, KeyError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"guest image: {error}\n")


if __name__ == "__main__":
    main()
