"""Adversarial witness for PR #3090 Round 2 (V1): lease/ownership split on failed removal.

Failure mode named before the test:
`packages/spine/tests/db_util.py` releases the lock file descriptor and clears `_lease = None`
in `remove_container()`'s `finally:` block (lines 513-515) and in `_create_container()`'s
`except BaseException:` block (lines 320-324) whenever `_remove_owned()` raises, but leaves
`_started_id`, `_started_pid`, and `_frozen` intact, while `_running_owned()` (lines 441-445)
never checks `_lease`.

After a transient `_remove_owned()` failure:
1. `_running_owned()` stays True without a lease, so `stop_db()` still tears down databases on
   an unleased container and `start_db()` takes `_reuse()` with `_lease is None` while another
   process in the same checkout can freely acquire `worker-N.lock` and remove the live container.
2. When the process later cleans up via `remove_container()` or `atexit` (`_remove_started()`),
   `remove_container()` sees `_lease is None`, silently returns, and permanently leaks the
   running container and its anonymous volume even after Docker is healthy again.
3. If another process in the same checkout acquires the released lock, replaces the container
   with a new owned container, and is SIGKILLed, the original process's stale `_started_pid`
   causes `_remove_owned()` (line 284) to skip `_recover_owned_id(receipt)`, unlink the new
   receipt, and fail `docker create` with a name conflict against its own checkout's container.

All Docker and PostgreSQL interactions here are deterministic in-process fakes with fictional
IDs; no timing or live Docker daemon is involved.
"""
from __future__ import annotations

import fcntl
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import types
import unittest
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from packages.spine.tests import db_util  # noqa: E402


FIRST_ID = "a" * 64
SECOND_ID = "b" * 64
THIRD_ID = "c" * 64
SIGKILL_OWNER_ID = "f" * 64


def _make_psycopg_stub() -> types.ModuleType:
    class _Error(Exception):
        pass

    class _OperationalError(_Error):
        pass

    class _ObjectInUse(_Error):
        pass

    class _TransactionStatus:
        IDLE = 0

    class _SQL:
        def __init__(self, text: str) -> None:
            self._text = text

        def format(self, *args):
            rendered = self._text
            for arg in args:
                rendered = rendered.replace("{}", str(arg), 1)
            return _SQL(rendered)

        def __str__(self) -> str:
            return self._text

    mod = types.ModuleType("psycopg")
    mod.Error = _Error
    mod.OperationalError = _OperationalError
    mod.errors = types.SimpleNamespace(ObjectInUse=_ObjectInUse)
    mod.pq = types.SimpleNamespace(TransactionStatus=_TransactionStatus)
    mod.sql = types.SimpleNamespace(SQL=_SQL, Literal=_SQL, Identifier=_SQL)
    return mod


class _FakeDaemon:
    def __init__(self) -> None:
        self.containers: dict[str, dict] = {}
        self.ids = iter((FIRST_ID, SECOND_ID, THIRD_ID))
        self.fail_rm_once = False
        self.commands: list[tuple[str, ...]] = []

    def __call__(self, *args: str, stdin: bytes | None = None, timeout: int = 120):
        self.commands.append(args)
        action, rest = args[1], list(args[2:])
        if action == "ps":
            found = list(self.containers)
            for idx, arg in enumerate(rest):
                if arg == "--filter":
                    key, val = rest[idx + 1].split("=", 1)
                    if key == "id":
                        found = [cid for cid in found if cid.startswith(val)]
                    elif key == "label":
                        lk, _, lv = val.partition("=")
                        found = [cid for cid in found if self.containers[cid]["labels"].get(lk) == lv]
                    elif key == "name":
                        found = [cid for cid in found if re.search(val, "/" + self.containers[cid]["name"])]
            return subprocess.CompletedProcess(args, 0, "".join(cid + "\n" for cid in found).encode(), b"")
        if action == "create":
            cidfile = Path(rest[rest.index("--cidfile") + 1])
            name = rest[rest.index("--name") + 1]
            labels = dict(rest[idx + 1].split("=", 1) for idx, arg in enumerate(rest) if arg == "--label")
            if any(item["name"] == name for item in self.containers.values()):
                return subprocess.CompletedProcess(
                    args, 125, b"", f'Conflict: container name "/{name}" already in use'.encode(),
                )
            cid = next(self.ids)
            self.containers[cid] = {"name": name, "labels": labels, "running": False}
            cidfile.write_text(cid, encoding="ascii")
            return subprocess.CompletedProcess(args, 0, (cid + "\n").encode(), b"")
        if action == "start":
            self.containers[rest[-1]]["running"] = True
            return subprocess.CompletedProcess(args, 0, b"", b"")
        if action == "inspect":
            cid = rest[-1]
            info = self.containers.get(cid)
            if info is None:
                return subprocess.CompletedProcess(args, 1, b"", f"Error: No such object: {cid}".encode())
            return subprocess.CompletedProcess(
                args, 0, f"/{info['name']} {str(info['running']).lower()}\n".encode(), b"",
            )
        if action == "rm":
            target = rest[-1]
            if self.fail_rm_once:
                self.fail_rm_once = False
                return subprocess.CompletedProcess(args, 1, b"", b"Error response from daemon: transient rm failure")
            if target in self.containers:
                del self.containers[target]
                return subprocess.CompletedProcess(args, 0, b"", b"")
            return subprocess.CompletedProcess(
                args, 1, b"", f"Error response from daemon: No such container: {target}".encode(),
            )
        return subprocess.CompletedProcess(args, 0, b"", b"")


class _FakeAdminConn:
    def __init__(self, fingerprint: str = "fictional-cluster-fp") -> None:
        self.fingerprint = fingerprint
        self.executed: list[str] = []

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def execute(self, statement, *args):
        self.executed.append(str(statement))
        return types.SimpleNamespace(fetchone=lambda: (self.fingerprint,))


class DbUtilLeaseOwnershipSplitAttackTests(unittest.TestCase):
    def setUp(self) -> None:
        try:
            import psycopg  # noqa: F401
        except ModuleNotFoundError:
            self.enterContext(mock.patch.dict(sys.modules, {"psycopg": _make_psycopg_stub()}))
        self.daemon = _FakeDaemon()
        self.admin = _FakeAdminConn()
        self.state = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="libration-attack-3090-"))) / "db"
        self.capture = types.SimpleNamespace(
            digest="fictional-digest-001",
            bridge=None,
            migrations=[types.SimpleNamespace(version="0001", name="0001_fictional.sql", source=b"SELECT 1")],
        )
        for attr, val in {
            "_started_id": None,
            "_started_pid": None,
            "_last_caller": None,
            "_frozen": None,
            "_lease": None,
            "_capture": lambda: self.capture,
            "_run": self.daemon,
            "_state_dir": lambda: self.state,
            "_admin": lambda: self.admin,
        }.items():
            self.enterContext(mock.patch.object(db_util, attr, val))
        self.enterContext(mock.patch.object(db_util.time, "sleep"))
        self.addCleanup(self._safe_cleanup)

    def _safe_cleanup(self) -> None:
        self.daemon.fail_rm_once = False
        db_util.remove_container()

    def _lock_is_exclusively_held(self) -> bool:
        lock_path = self.state / f"worker-{db_util.WORKER}.lock"
        with lock_path.open("rb") as probe:
            try:
                fcntl.flock(probe, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                return True
            fcntl.flock(probe, fcntl.LOCK_UN)
            return False

    def test_negative_control_healthy_lifecycle_holds_lease_on_reuse_and_cleans_on_remove(self) -> None:
        """Negative control: normal start_db -> stop_db -> start_db reuse -> remove_container works cleanly."""
        db_util.start_db()
        self.assertEqual(db_util._started_id, FIRST_ID)
        self.assertIsNotNone(db_util._lease)
        self.assertTrue(self._lock_is_exclusively_held())

        db_util.stop_db()
        db_util.start_db()
        self.assertEqual(db_util._started_id, FIRST_ID)
        self.assertIsNotNone(db_util._lease)
        self.assertTrue(self._lock_is_exclusively_held())

        db_util.remove_container()
        self.assertIsNone(db_util._lease)
        self.assertIsNone(db_util._started_id)
        self.assertEqual(self.daemon.containers, {})
        self.assertFalse(self._lock_is_exclusively_held())

    def test_failed_remove_container_must_not_permit_unleased_stop_reuse_or_silent_exit_leak(self) -> None:
        """After transient remove_container() failure releases _lease, stop_db/start_db must not act unleased or leak on exit."""
        db_util.start_db()
        self.assertEqual(db_util._started_id, FIRST_ID)
        self.assertTrue(self._lock_is_exclusively_held())

        self.daemon.fail_rm_once = True
        with self.assertRaisesRegex(RuntimeError, "transient rm failure"):
            db_util.remove_container()
        self.assertIsNone(db_util._lease)
        self.assertFalse(self._lock_is_exclusively_held())

        # Once _lease is released, this process must no longer treat the container as owned or drop its database.
        self.assertFalse(
            db_util._running_owned(),
            "_running_owned() remained True after remove_container() released _lease",
        )
        self.admin.executed.clear()
        db_util.stop_db()
        self.assertFalse(
            any("DROP DATABASE" in q for q in self.admin.executed),
            "stop_db() dropped postgres on a container whose lease was already released",
        )

        # Next start_db() must hold an active exclusive lease, and clean remove_container() must remove the container.
        db_util.start_db()
        self.assertIsNotNone(db_util._lease, "start_db() succeeded without holding a worker lease")
        self.assertTrue(
            self._lock_is_exclusively_held(),
            "start_db() succeeded while worker flock remained unlocked to concurrent processes",
        )
        db_util.remove_container()
        self.assertEqual(
            self.daemon.containers,
            {},
            "clean remove_container()/atexit leaked the running container because _lease was None",
        )

    def test_failed_rebuild_remove_owned_must_not_leave_unleased_reuse_or_exit_leak(self) -> None:
        """After transient _remove_owned failure during _create_container rebuild, later start_db must re-acquire lease."""
        db_util.start_db()
        self.assertEqual(db_util._started_id, FIRST_ID)

        alt_capture = types.SimpleNamespace(
            digest="fictional-digest-002",
            bridge=None,
            migrations=self.capture.migrations,
        )
        self.daemon.fail_rm_once = True
        with mock.patch.object(db_util, "_capture", return_value=alt_capture):
            with self.assertRaisesRegex(RuntimeError, "transient rm failure"):
                db_util.start_db()
        self.assertIsNone(db_util._lease)

        # Returning to the original digest must not silently reuse the unleased container or leak it on exit.
        db_util.start_db()
        self.assertIsNotNone(db_util._lease, "start_db() reused an unleased container after failed rebuild")
        self.assertTrue(self._lock_is_exclusively_held())
        db_util.remove_container()
        self.assertEqual(
            self.daemon.containers,
            {},
            "clean remove_container()/atexit leaked the container after failed rebuild",
        )

    def test_failed_remove_container_must_not_wedge_recovery_when_peer_container_is_sigkilled(self) -> None:
        """If another checkout process replaces the container after lease release and dies via SIGKILL, retry must reclaim it."""
        db_util.start_db()
        receipt = self.state / f"worker-{db_util.WORKER}.cid"
        owner_key, owner_val = db_util._checkout_label(receipt).split("=", 1)

        self.daemon.fail_rm_once = True
        with self.assertRaisesRegex(RuntimeError, "transient rm failure"):
            db_util.remove_container()
        self.assertIsNone(db_util._lease)

        # Peer process in the same checkout acquires the released lock, replaces FIRST_ID with SIGKILL_OWNER_ID, then dies.
        del self.daemon.containers[FIRST_ID]
        self.daemon.containers[SIGKILL_OWNER_ID] = {
            "name": db_util.CONTAINER,
            "labels": {owner_key: owner_val},
            "running": True,
        }
        receipt.write_text(SIGKILL_OWNER_ID, encoding="ascii")

        # Next start_db() must reclaim SIGKILL_OWNER_ID via _recover_owned_id(receipt), not fail with name conflict.
        db_util.start_db()
        self.assertEqual(db_util._started_id, SECOND_ID)
        self.assertEqual(list(self.daemon.containers), [SECOND_ID])
        db_util.remove_container()
        self.assertEqual(self.daemon.containers, {})


if __name__ == "__main__":
    unittest.main()
