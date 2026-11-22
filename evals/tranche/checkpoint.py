"""Durable file publication for one ordinary tranche output."""
import fcntl
import json
import os
import stat
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile


@contextmanager
def output_lock():
    # The output inode changes at each save. Keep its lock name stable for
    # waiters, including another command starting before the first case.
    with open(os.environ["TRANCHE_OUT"] + ".lock", "ab") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


@contextmanager
def _staged(path, data):
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        staged = Path(stream.name)
        try:
            if stream.write(data) != len(data):
                raise OSError("incomplete checkpoint write")
            stream.flush()
            os.fsync(stream.fileno())
            yield staged
        finally:
            staged.unlink(missing_ok=True)


def _sync_directory(path):
    directory = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def save(path, record):
    """Publish the whole next case checkpoint or final summary in one rename."""
    path = Path(path)
    data = json.dumps(record, indent=1, default=str).encode("utf-8")
    with _staged(path, data) as staged:
        if path.exists():
            staged.chmod(stat.S_IMODE(path.stat().st_mode))
        os.replace(staged, path)
        _sync_directory(path.parent)


def save_original(path, original):
    if not path.exists():
        with _staged(path, original) as staged:
            try:
                os.link(staged, path)
            except FileExistsError:
                pass  # another publisher won; check its bytes below
            else:
                _sync_directory(path.parent)
                return
    if path.read_bytes() != original:
        raise ValueError("the existing checkpoint archive differs from its digest")
    _sync_directory(path.parent)
