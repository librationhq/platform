"""Read and durably publish an ordinary tranche result on a local POSIX filesystem."""
import fcntl
import json
import os
import stat
from contextlib import contextmanager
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
    record = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(record, dict) or not isinstance(record.get("results"), list):
        raise ValueError("checkpoint must contain a results list")
    rows = record["results"]
    for row in rows:
        if (not isinstance(row, dict)
                or not isinstance(row.get("id"), str)
                or not isinstance(row.get("classes"), list)
                or not all(isinstance(label, str) for label in row["classes"])
                or not isinstance(row.get("passed"), bool)
                or "spend_total_usd" not in row):
            raise ValueError("checkpoint contains an unreadable result row")
    return record


def read_results(path):
    return read_record(path)["results"]


def save(path, record):
    """Publish all rows together, keeping the previous file until the new one is synced."""
    data = json.dumps(record, indent=1, default=str).encode("utf-8")
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        staged = Path(stream.name)
        try:
            try:
                mode = path.stat().st_mode
            except FileNotFoundError:
                pass  # A new result keeps the staged file's private mode.
            else:
                os.fchmod(stream.fileno(), stat.S_IMODE(mode))
            if stream.write(data) != len(data):
                raise OSError("incomplete checkpoint write")
            stream.flush()
            os.fsync(stream.fileno())
            os.replace(staged, path)
            directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
        finally:
            staged.unlink(missing_ok=True)
