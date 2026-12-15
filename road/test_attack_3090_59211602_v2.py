"""Adversarial witness for PR #3090 Round 2 (head 59211602, Independent Reviewer V2):
split-brain worker lease release in packages/spine/tests/db_util.py.

Fault:
- `remove_container()` (lines 506-515) and `_create_container()` (lines 315-324)
  close the lock file descriptor and clear `_lease = None` when `_remove_owned()`
  raises (for example on a transient Docker removal error), leaving `_started_id`,
  `_started_pid`, and `_frozen` intact.
- `_running_owned()` (lines 441-445) and `_reuse()` (lines 448-470) never verify
  that `_lease` is held by `os.getpid()`.

Behavioral consequences (reproduced deterministically via real OS flock + fake daemon):
1. Mutual exclusion breach on `start_db()`: after the OS flock is released, another
   process acquires the exclusive worker flock, while the first process's `start_db()`
   still takes `_reuse()` against the unleased container.
2. Mutual exclusion breach on `stop_db()`: while the contender holds the exclusive
   worker flock, the first process's `stop_db()` still terminates client backends and
   executes `DROP DATABASE IF EXISTS postgres WITH (FORCE)`.
3. Silent container/volume leak on clean exit: a subsequent `start_db()` in the same
   process succeeds via `_reuse()` without re-acquiring `_lease`; on normal exit,
   `atexit` (`_remove_started()` -> `remove_container()`) sees `_lease is None` and
   silently skips removal, leaving the container running.
4. Same split-brain after a rebuild fails in `_create_container()` lines 315-324.
"""

from __future__ import annotations

import fcntl
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine.tests import db_util  # noqa: E402

FIRST_CID = "a" * 64
SECOND_CID = "b" * 64


def _ensure_psycopg_module():
    """Supply a minimal psycopg stub only when psycopg is absent in a stdlib venv."""
    if importlib.util.find_spec("psycopg") is not None:
        return mock.patch.dict(sys.modules, {})
    mod = ModuleType("psycopg")

    class Error(Exception):
        pass

    class OperationalError(Error):
        pass

    class ObjectInUse(Error):
        pass

    mod.Error = Error
    mod.OperationalError = OperationalError
    mod.errors = SimpleNamespace(ObjectInUse=ObjectInUse)
    mod.pq = SimpleNamespace(TransactionStatus=SimpleNamespace(IDLE=0))
    return mock.patch.dict(sys.modules, {"psycopg": mod})


class _FakeDockerDaemon:
    """Deterministic in-process Docker stand-in with fictional container IDs."""

    def __init__(self) -> None:
        self.containers: dict[str, dict[str, object]] = {}
        self.ids = iter((FIRST_CID, SECOND_CID))
        self.fail_rm = False
        self.rm_calls: list[tuple[str, ...]] = []

    def __call__(self, *args: str, stdin: bytes | None = None, timeout: int = 120):
        action, rest = args[1], list(args[2:])
        if action == "ps":
            found = list(self.containers)
            for idx, token in enumerate(rest):
                if token != "--filter":
                    continue
                key, value = rest[idx + 1].split("=", 1)
                if key == "id":
                    found = [cid for cid in found if cid.startswith(value)]
                elif key == "label":
                    lkey, _, lval = value.partition("=")
                    found = [
                        cid for cid in found
                        if self.containers[cid]["labels"].get(lkey) == lval
                    ]
                elif key == "name":
                    expected = value.removeprefix("^/").removesuffix("$")
                    found = [
                        cid for cid in found
                        if self.containers[cid]["name"] == expected
                    ]
            return subprocess.CompletedProcess(
                args, 0, "".join(f"{cid}\n" for cid in found).encode(), b""
            )
        if action == "create":
            cidfile = Path(rest[rest.index("--cidfile") + 1])
            name = rest[rest.index("--name") + 1]
            labels = dict(
                rest[i + 1].split("=", 1) for i, tok in enumerate(rest) if tok == "--label"
            )
            if any(c["name"] == name for c in self.containers.values()):
                return subprocess.CompletedProcess(
                    args, 125, b"", b"container name is already in use"
                )
            cid = next(self.ids)
            self.containers[cid] = {"name": name, "labels": labels, "running": False}
            cidfile.write_text(cid, encoding="ascii")
            return subprocess.CompletedProcess(args, 0, f"{cid}\n".encode(), b"")
        if action == "start":
            self.containers[rest[-1]]["running"] = True
            return subprocess.CompletedProcess(args, 0, b"", b"")
        if action == "inspect":
            entry = self.containers.get(rest[-1])
            if entry is None:
                return subprocess.CompletedProcess(args, 1, b"", b"Error: No such object")
            state = "true" if entry["running"] else "false"
            return subprocess.CompletedProcess(
                args, 0, f"/{entry['name']} {state}\n".encode(), b""
            )
        if action == "rm":
            self.rm_calls.append(args)
            if self.fail_rm:
                return subprocess.CompletedProcess(
                    args, 1, b"", b"transient fictional daemon rm error"
                )
            target = rest[-1]
            if target not in self.containers:
                return subprocess.CompletedProcess(
                    args, 1, b"", f"Error response from daemon: No such container: {target}".encode()
                )
            del self.containers[target]
            return subprocess.CompletedProcess(args, 0, b"", b"")
        return subprocess.CompletedProcess(args, 0, b"", b"")


class _FakeAdminConnection:
    """Records administrative database drops and answers cluster fingerprint queries."""

    def __init__(self, log: list[str], fingerprint: str = "fictional-cluster-fp") -> None:
        self._log = log
        self._fingerprint = fingerprint

    def __enter__(self) -> _FakeAdminConnection:
        return self

    def __exit__(self, *_exc) -> bool:
        return False

    def execute(self, statement, _params=None):
        text = str(statement)
        self._log.append(text)
        if "shobj_description" in text:
            return SimpleNamespace(fetchone=lambda: (None,))
        return SimpleNamespace(fetchone=lambda: (self._fingerprint,))


class DbUtilLeaseSplitBrainWitness(unittest.TestCase):
    def setUp(self) -> None:
        self.enterContext(_ensure_psycopg_module())
        self.daemon = _FakeDockerDaemon()
        self.admin_sql: list[str] = []
        self.state_dir = Path(self.enterContext(tempfile.TemporaryDirectory())) / "db-state"
        self.current_digest = "fictional-digest-alpha"

        def fake_capture():
            return SimpleNamespace(
                digest=self.current_digest,
                bridge=None,
                migrations=[
                    SimpleNamespace(
                        version="0001", name="0001_fictional.sql", source=b"SELECT 1;"
                    )
                ],
            )

        for attr, val in {
            "_started_id": None,
            "_started_pid": None,
            "_last_caller": None,
            "_frozen": None,
            "_lease": None,
            "_atexit_registered": True,
            "_capture": fake_capture,
            "_run": self.daemon,
            "_state_dir": lambda: self.state_dir,
            "_admin": lambda: _FakeAdminConnection(self.admin_sql),
        }.items():
            self.enterContext(mock.patch.object(db_util, attr, val))
        self.enterContext(mock.patch.object(db_util.time, "sleep"))
        self.addCleanup(self._cleanup_lease)

    def _cleanup_lease(self) -> None:
        if db_util._lease is not None and db_util._lease[0] == os.getpid():
            os.close(db_util._lease[1])
            db_util._lease = None

    def _hold_contender_flock(self) -> int:
        lock_path = self.state_dir / f"worker-{db_util.WORKER}.lock"
        fd = os.open(lock_path, os.O_CREAT | os.O_RDONLY | os.O_NOFOLLOW, 0o600)
        self.addCleanup(self._close_fd_if_open, fd)
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return fd

    def _close_fd_if_open(self, fd: int) -> None:
        try:
            os.close(fd)
        except OSError:
            pass

    def test_negative_control_clean_lifecycle_enforces_flock_and_cleans_up(self) -> None:
        """Negative control: healthy start -> warm reuse -> clean remove -> contender lock works."""
        db_util.start_db()
        self.assertEqual(set(self.daemon.containers), {FIRST_CID})

        # Warm reuse while holding the lease keeps the same container.
        db_util.start_db()
        self.assertEqual(set(self.daemon.containers), {FIRST_CID})

        # Clean removal removes container and releases the flock.
        db_util.remove_container()
        self.assertEqual(self.daemon.containers, {})

        # Once a contender holds the worker flock, start_db() refuses and stop_db() does no drops.
        self._hold_contender_flock()
        drops_before = sum("DROP DATABASE" in q for q in self.admin_sql)
        with self.assertRaisesRegex(RuntimeError, "another process"):
            db_util.start_db()
        db_util.stop_db()
        drops_after = sum("DROP DATABASE" in q for q in self.admin_sql)
        self.assertEqual(drops_after, drops_before)

    def test_failed_remove_container_enforces_flock_on_start_db_against_contender(self) -> None:
        """After transient remove_container() releases the flock, start_db() must refuse while a contender holds it."""
        db_util.start_db()
        self.daemon.fail_rm = True
        with self.assertRaisesRegex(RuntimeError, "transient fictional daemon rm error"):
            db_util.remove_container()
        self.daemon.fail_rm = False

        # Contender legitimately acquires the exclusive worker flock.
        self._hold_contender_flock()

        with self.assertRaisesRegex(
            RuntimeError,
            "another process",
            msg="start_db() bypassed the exclusive worker flock via unleased _reuse()",
        ):
            db_util.start_db()

    def test_failed_remove_container_prevents_unleased_stop_db_against_contender(self) -> None:
        """After transient remove_container() releases the flock, stop_db() must not drop postgres while contended."""
        db_util.start_db()
        self.daemon.fail_rm = True
        with self.assertRaisesRegex(RuntimeError, "transient fictional daemon rm error"):
            db_util.remove_container()
        self.daemon.fail_rm = False

        self._hold_contender_flock()
        drops_before = sum("DROP DATABASE" in q for q in self.admin_sql)
        db_util.stop_db()
        drops_after = sum("DROP DATABASE" in q for q in self.admin_sql)
        self.assertEqual(
            drops_after,
            drops_before,
            "stop_db() dropped postgres on an unleased container while a contender held the worker flock",
        )

    def test_failed_remove_container_does_not_silently_leak_container_on_atexit(self) -> None:
        """After transient remove_container() failure clears, next start_db() + atexit must remove the container."""
        db_util.start_db()
        self.daemon.fail_rm = True
        with self.assertRaisesRegex(RuntimeError, "transient fictional daemon rm error"):
            db_util.remove_container()
        self.daemon.fail_rm = False

        # Next class in the same process calls start_db() once Docker recovers.
        db_util.start_db()

        # Normal process exit invokes atexit (_remove_started): zero containers may remain.
        db_util._remove_started()
        self.assertEqual(
            self.daemon.containers,
            {},
            "atexit silently skipped removal and leaked owned container after unleased reuse",
        )

    def test_failed_rebuild_enforces_flock_and_does_not_leak_on_atexit(self) -> None:
        """After a rebuild's _remove_owned() fails and clears _lease, next class must not reuse unleased or leak."""
        db_util.start_db()
        self.assertEqual(set(self.daemon.containers), {FIRST_CID})

        # Class B triggers a rebuild (changed migration digest) whose docker rm fails transiently.
        self.current_digest = "fictional-digest-beta"
        self.daemon.fail_rm = True
        with self.assertRaisesRegex(RuntimeError, "transient fictional daemon rm error"):
            db_util.start_db()
        self.daemon.fail_rm = False

        # Class C restores original digest while a contender holds the worker flock.
        self.current_digest = "fictional-digest-alpha"
        contender_fd = self._hold_contender_flock()
        with self.assertRaisesRegex(
            RuntimeError,
            "another process",
            msg="Class C bypassed the worker flock via unleased _reuse() after failed rebuild",
        ):
            db_util.start_db()

        # Once contender releases the lock, recovery + atexit must remove all owned containers.
        self._close_fd_if_open(contender_fd)
        db_util.start_db()
        db_util._remove_started()
        self.assertEqual(self.daemon.containers, {})


if __name__ == "__main__":
    unittest.main()
