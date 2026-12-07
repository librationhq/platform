"""Prepare inert macOS service artifacts from the pinned runner release."""

import argparse
import gzip
import hashlib
import json
import os
import plistlib
import posixpath
from pathlib import Path, PurePosixPath
import re
import subprocess
import tarfile
import zlib


INSTALL = "/Library/Application Support/LibrationRunner"
RELEASE_SHA = "25a065af409ffa317ab4d5a3b614dd15fc9c40f2172bc1b35a1b1258e919a388"
LABEL = "org.libration.platform-runner"
RESERVED = {".env", ".path", ".runner", ".credentials", ".credentials_rsaparams",
            ".runner_migrated", ".credentials_migrated", ".service", "_work", "_diag", "_tmp"}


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
        if key in {b"path", b"linkpath", b"size", b"hdrcharset"} and b"\x00" in val:
            raise ValueError("embedded NUL in PAX header value")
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


def _check_header_buf(buf):
    if len(buf) == tarfile.BLOCKSIZE and any(buf):
        if buf[257:265] != b"ustar\x0000" and any(buf[345:500]):
            raise ValueError("unexpected USTAR prefix on non-USTAR tar header")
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
    if not (2 * block <= len(tail) <= max_padding and len(tail) % block == 0 and not any(tail)):
        raise ValueError("tar archive did not end with valid zero-block padding")


class _StrictTarInfo(tarfile.TarInfo):
    @classmethod
    def frombuf(cls, buf, encoding, errors):
        _check_header_buf(buf)
        try:
            obj = super().frombuf(buf, encoding, errors)
        except (tarfile.InvalidHeaderError, tarfile.TruncatedHeaderError, tarfile.EmptyHeaderError) as error:
            raise ValueError("invalid or truncated tar header") from error
        return _post_frombuf_check(obj, buf)

    if hasattr(tarfile.TarInfo, "_frombuf"):
        @classmethod
        def _frombuf(cls, buf, encoding, errors, **kwargs):
            _check_header_buf(buf)
            try:
                obj = super()._frombuf(buf, encoding, errors, **kwargs)
            except (tarfile.InvalidHeaderError, tarfile.TruncatedHeaderError, tarfile.EmptyHeaderError) as error:
                raise ValueError("invalid or truncated tar header") from error
            return _post_frombuf_check(obj, buf)

    @classmethod
    def fromtarfile(cls, tarfile_obj):
        return _final_member_check(super().fromtarfile(tarfile_obj))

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
            member = super()._proc_pax(tarfile_obj)
        finally:
            tarfile_obj._strict_pax_seen = False
            tarfile_obj.fileobj = underlying
        headers = member.pax_headers
        if any(key.startswith("GNU.sparse.") for key in headers):
            raise ValueError("unexpected sparse runner archive entry")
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
        if "size" in headers and (not re.fullmatch(r"[0-9]+", headers["size"]) or int(headers["size"]) != member.size):
            raise ValueError("unexpected PAX size header")
        return _final_member_check(member)

    def _proc_gnulong(self, tarfile_obj):
        seen = getattr(tarfile_obj, "_strict_gnu_seen", set())
        if getattr(tarfile_obj, "_strict_pax_seen", False) or self.type in seen:
            raise ValueError("unexpected mixed or duplicate extended tar header")
        if not (0 < self.size <= 65536):
            raise ValueError("malformed GNU long header size")
        raw = _read_exact(tarfile_obj.fileobj, self._block(self.size))
        _validate_gnulong_raw(raw, self.size)
        raw_long = raw[:self.size].rstrip(b"\x00")
        underlying = tarfile_obj.fileobj
        tarfile_obj.fileobj = _PrefixReader(raw, underlying)
        tarfile_obj._strict_gnu_seen = seen | {self.type}
        try:
            member = super()._proc_gnulong(tarfile_obj)
        finally:
            tarfile_obj._strict_gnu_seen = seen
            tarfile_obj.fileobj = underlying
        if self.type == tarfile.GNUTYPE_LONGNAME:
            member._had_gnulong_name = True
            if raw_long.endswith(b"/") and member.type != tarfile.DIRTYPE:
                raise ValueError("non-directory GNU longname ends with '/'")
        return _final_member_check(member)

    def _proc_sparse(self, tarfile_obj):
        raise ValueError("unexpected sparse runner archive entry")


def archive_inventory(archive):
    entries = {}
    with tarfile.open(fileobj=archive, mode="r:gz", tarinfo=_StrictTarInfo) as tar:
        if tar.pax_headers:
            raise ValueError("unexpected global PAX tar header")
        for member in tar:
            if tar.pax_headers:
                raise ValueError("unexpected global PAX tar header")
            path = PurePosixPath(member.name)
            if path == PurePosixPath(".") and member.isdir():
                if member.size != 0:
                    raise ValueError("unexpected runner directory size")
                continue
            name = path.as_posix()
            if (not path.parts or path.is_absolute() or ".." in path.parts or not name.isascii() or
                    any(ord(c) < 32 or ord(c) == 127 for c in name) or
                    path.parts[0].lower() in RESERVED or name in entries):
                raise ValueError("unexpected runner archive path")
            if member.isdir():
                if member.size != 0:
                    raise ValueError("unexpected runner directory size")
                entries[name] = ["directory"]
            elif member.isfile():
                with tar.extractfile(member) as file:
                    entries[name] = ["file", hashlib.file_digest(file, "sha256").hexdigest()]
            elif member.issym():
                if member.size != 0:
                    raise ValueError("unexpected runner symlink size")
                target = member.linkname
                if (not target or not target.isascii() or target.startswith("/") or
                        any(ord(c) < 32 or ord(c) == 127 for c in target)):
                    raise ValueError("unsafe runner archive symlink")
                entries[name] = ["symlink", target]
            else:
                raise ValueError("unexpected runner archive entry type")
        if tar.pax_headers:
            raise ValueError("unexpected global PAX tar header")
        _verify_tar_eof(tar)
    for name in list(entries):
        for parent in PurePosixPath(name).parents:
            if parent != PurePosixPath(".") and entries.setdefault(parent.as_posix(), ["directory"]) != ["directory"]:
                raise ValueError("runner archive path traverses a non-directory")
    for name, item in entries.items():
        if item[0] != "symlink":
            continue
        current = PurePosixPath(name).parent
        for part in item[1].split("/"):
            if current != PurePosixPath(".") and entries.get(current.as_posix(), [""])[0] != "directory":
                raise ValueError("unsafe runner archive symlink")
            if part == "..":
                if current == PurePosixPath("."):
                    raise ValueError("unsafe runner archive symlink")
                current = current.parent
            elif part not in {"", "."}:
                current = current / part
                if current.parts[0].lower() in RESERVED:
                    raise ValueError("unsafe runner archive symlink")
        if current == PurePosixPath(".") or entries.get(current.as_posix(), [""])[0] not in {"file", "directory"}:
            raise ValueError("unsafe runner archive symlink")
    if len({name.casefold() for name in entries}) != len(entries):
        raise ValueError("case-colliding runner archive entries")
    if any(entries.get(name, [""])[0] != "file" for name in (
        "config.sh", "bin/Runner.Listener", "bin/Runner.Worker", "bin/RunnerService.js", "externals/node24/bin/node",
    )):
        raise ValueError("pinned archive is missing service files")
    return entries


def make_inventory(archive, launcher_digest, guard_digest, output):
    if not all(re.fullmatch(r"[0-9a-f]{64}", pin) for pin in (launcher_digest, guard_digest)):
        raise ValueError("expected approved launcher and guard SHA-256 digests")
    with archive.open("rb") as source:
        if hashlib.file_digest(source, "sha256").hexdigest() != RELEASE_SHA:
            raise ValueError("official runner archive SHA-256 differs")
        source.seek(0)
        entries = archive_inventory(source)
    plan = {"archive_sha256": RELEASE_SHA, "launcher_sha256": launcher_digest, "guard_sha256": guard_digest,
            "app": entries}
    with output.open("x", encoding="ascii") as file:
        json.dump(plan, file, sort_keys=True, indent=2, ensure_ascii=True)
        file.write("\n")


def plists(output):
    output.mkdir(mode=0o700)
    spec = {
        "Label": LABEL,
        "ProgramArguments": ["/usr/bin/env", "-i", "/usr/bin/perl", f"{INSTALL}/runner-service.pl", "listen"],
        "RunAtLoad": True,
        "KeepAlive": {"SuccessfulExit": False},
        "ThrottleInterval": 30,
        "ExitTimeOut": 45,
        "Umask": 0o077,
    }
    for file, value in (("launch-agent.plist", spec), ("launch-daemon.plist", {**spec, "UserName": "libration-ci"})):
        path = output / file
        with path.open("xb") as data:
            plistlib.dump(value, data)
        subprocess.run(["/usr/bin/plutil", "-lint", path], check=True)


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    plist_command = commands.add_parser("plists")
    plist_command.add_argument("output", type=Path)
    inventory_command = commands.add_parser("inventory")
    inventory_command.add_argument("archive", type=Path)
    inventory_command.add_argument("launcher_sha256")
    inventory_command.add_argument("guard_sha256")
    inventory_command.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "plists":
            plists(args.output)
        else:
            make_inventory(args.archive, args.launcher_sha256, args.guard_sha256, args.output)
    except (OSError, ValueError, tarfile.TarError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"runner-service prepare: {error}\n")


if __name__ == "__main__":
    main()
