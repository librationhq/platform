"""Read and durably publish an ordinary tranche result on a local POSIX filesystem."""
import fcntl
import json
import math
import os
import stat
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile


@contextmanager
def output_lock(path):
    """Hold the output lock and report whether another publisher held it first."""
    # Replacing the result changes its inode, so wait on a persistent sibling.
    with path.with_name(path.name + ".lock").open("ab") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            fcntl.flock(lock, fcntl.LOCK_EX)
            waited = True
        else:
            waited = False
        yield waited


def read_record(path):
    return read_publication(path)[1]


def _reject_constant(token):
    raise ValueError(f"checkpoint contains non-standard JSON constant {token!r}")


def _finite_float(token):
    value = float(token)
    if not math.isfinite(value):
        raise ValueError(f"checkpoint contains non-finite JSON number {token!r}")
    return value


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"checkpoint contains duplicate JSON key {key!r}")
        obj[key] = value
    return obj


def read_publication(path):
    contents = path.read_bytes()
    record = json.loads(
        contents.decode("utf-8"),
        parse_constant=_reject_constant,
        parse_float=_finite_float,
        object_pairs_hook=_unique_object,
    )
    if not isinstance(record, dict) or not isinstance(record.get("results"), list):
        raise ValueError("checkpoint must contain a results list")
    recorded = record.get("recorded_results", [])
    if not isinstance(recorded, list):
        raise ValueError("checkpoint must contain a recorded results list")
    for row in (*record["results"], *recorded):
        if (not isinstance(row, dict)
                or not isinstance(row.get("id"), str)
                or not isinstance(row.get("classes"), list)
                or not all(isinstance(label, str) for label in row["classes"])
                or "passed" not in row
                or (row["passed"] is not None and not isinstance(row["passed"], bool))
                or "spend_total_usd" not in row):
            raise ValueError("checkpoint contains an unreadable result row")
    return contents, record


def read_results(path):
    return read_record(path)["results"]


def save(path, record):
    """Publish all rows together, keeping the previous file until the new one is synced."""
    save_bytes(path, json.dumps(record, indent=1, allow_nan=False, default=str).encode("utf-8"))


def save_bytes(path, data):
    """Atomically publish a checkpoint's exact bytes with its existing mode."""
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        staged = Path(stream.name)
        try:
            try:
                st = path.lstat()
            except FileNotFoundError:
                pass  # A new result keeps the staged file's private mode.
            else:
                if stat.S_ISREG(st.st_mode):
                    os.fchmod(stream.fileno(), st.st_mode & 0o777)
            if stream.write(data) != len(data):
                raise OSError("incomplete checkpoint write")
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(staged, path)
            _sync_directory(path.parent)
        finally:
            staged.unlink(missing_ok=True)


def _sync_directory(path):
    directory = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def _verify_existing_archive(target, data):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | getattr(os, "O_CLOEXEC", 0)
    try:
        fd = os.open(target, flags)
    except OSError as exc:
        raise ValueError("existing resume archive cannot be verified safely") from exc
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ValueError("existing resume archive must be a regular file")
        if st.st_nlink != 1:
            raise ValueError("existing resume archive must not be hardlinked")
        if (st.st_mode & 0o7777) != 0o400:
            raise ValueError("existing resume archive must have mode 0400")
        chunks = []
        total = 0
        while True:
            chunk = os.read(fd, 65536)
            if not chunk:
                break
            total += len(chunk)
            if total > len(data):
                raise ValueError("existing resume archive disagrees with its contents")
            chunks.append(chunk)
        if b"".join(chunks) != data:
            raise ValueError("existing resume archive disagrees with its contents")
    finally:
        os.close(fd)


def archive(path, data):
    """Make the preceding publication recoverable before replacing it."""
    digest = sha256(data).hexdigest()
    target = path.with_name(f".tranche-resume-{digest}.json")
    with NamedTemporaryFile(dir=target.parent, prefix=".tranche-source-", delete=False) as stream:
        staged = Path(stream.name)
        try:
            if stream.write(data) != len(data):
                raise OSError("incomplete resume archive write")
            stream.flush()
            os.fchmod(stream.fileno(), 0o400)
            os.fsync(stream.fileno())
            try:
                os.link(staged, target)
            except FileExistsError:
                _verify_existing_archive(target, data)
            _sync_directory(target.parent)
        finally:
            staged.unlink(missing_ok=True)
    return {"file": target.name, "sha256": digest}
