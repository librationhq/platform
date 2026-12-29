"""Attack on #1073, round one: an owned container whose Docker receipt was never written.

Failure mode named before the test. `docker create --cidfile F` creates F empty, asks the
daemon to create the container, and writes the ID into F only after the daemon answers. An
interruption in that window leaves a container the daemon created under this worker's name,
carrying this lease's own `libration.spine-test-owner` label, while F is empty (the CLI was
killed) or absent (the CLI cancelled and removed it). A Ctrl-C reaches the CLI as well as
Python, and `subprocess.run` kills the CLI and re-raises KeyboardInterrupt. `_create_container`
recovers only through F, so the container and its anonymous volume stay. Every later
`start_db()` for that worker then fails on the name conflict until someone removes it by hand.
Before #1073, `_fresh_container` removed the name first, so this state healed itself.

Cured (#1536): when `docker create` is interrupted before writing the receipt (or leaves an empty
receipt on disk), `db_util` reclaims ONLY the container bearing this exact lease's owner label and
worker name, keeping cleanup strictly scoped to owned resources while preventing wedged retries.

The Docker daemon here is an in-process fake with fictional IDs. The interruption is raised at
the point where the CLI has not yet written the ID, as `subprocess.run` raises it on Ctrl-C.
No timing is involved.
"""
import contextlib
import io
import os
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from packages.spine.tests import db_util

FIRST = "d" * 64
SECOND = "e" * 64
THIRD = "f" * 64


class FakeDaemon:
    """Containers by ID: name and labels. `create` follows the CLI's receipt order."""

    def __init__(self):
        self.containers = {}
        self.ids = iter((FIRST, SECOND, THIRD))
        self.interrupt = None  # None, "empty", "absent", or "sigkill_cli"
        self.fail_rm = False
        self.commands = []

    def labelled(self, label):
        key, _, value = label.partition("=")
        return [cid for cid, c in self.containers.items()
                if key in c["labels"] and (not _ or c["labels"][key] == value)]

    def __call__(self, *args, stdin=None, timeout=120):
        self.commands.append(args)
        action, rest = args[1], list(args[2:])
        if action == "create":
            cidfile = Path(rest[rest.index("--cidfile") + 1])
            name = rest[rest.index("--name") + 1]
            labels = dict(rest[i + 1].split("=", 1) for i, a in enumerate(rest) if a == "--label")
            holder = next((cid for cid, c in self.containers.items() if c["name"] == name), None)
            if holder is not None:
                return subprocess.CompletedProcess(args, 125, b"", (
                    f'Error response from daemon: Conflict. The container name "/{name}" is '
                    f'already in use by container "{holder}".').encode())
            cidfile.write_text("")  # the CLI opens the receipt before it asks the daemon
            cid = next(self.ids)
            self.containers[cid] = {"name": name, "labels": labels, "running": False}
            if self.interrupt == "sigkill_cli":
                cidfile.unlink()
                return subprocess.CompletedProcess(args, -9, b"", b"")
            if self.interrupt is not None:
                if self.interrupt == "absent":
                    cidfile.unlink()
                raise KeyboardInterrupt
            cidfile.write_text(cid)
            return subprocess.CompletedProcess(args, 0, (cid + "\n").encode(), b"")
        if action == "ps":
            found = list(self.containers)
            for i, a in enumerate(rest):
                if a == "--filter":
                    key, value = rest[i + 1].split("=", 1)
                    if key == "id":
                        found = [cid for cid in found if cid.startswith(value)]
                    elif key == "label":
                        found = [cid for cid in found if cid in self.labelled(value)]
                    elif key == "name":  # Docker: a regular expression searched in "/<name>"
                        found = [cid for cid in found
                                 if re.search(value, "/" + self.containers[cid]["name"])]
            return subprocess.CompletedProcess(args, 0, "".join(c + "\n" for c in found).encode(), b"")
        if action == "rm":
            if self.fail_rm:
                return subprocess.CompletedProcess(args, 1, b"", b"transient docker rm failure")
            for target in (a for a in rest if not a.startswith("-")):
                cid = next((c for c, v in self.containers.items()
                            if target in (c, v["name"])), None)
                if cid is not None:
                    del self.containers[cid]
            return subprocess.CompletedProcess(args, 0, b"", b"")
        if action == "start":
            self.containers[rest[-1]]["running"] = True
            return subprocess.CompletedProcess(args, 0, b"", b"")
        if action == "inspect":
            c = self.containers.get(rest[-1])
            if c is None:
                return subprocess.CompletedProcess(args, 1, b"", b"Error: No such object")
            return subprocess.CompletedProcess(
                args, 0, f"/{c['name']} {str(c['running']).lower()}\n".encode(), b"")
        # `db_util._apply`'s program: a word as each file begins and one when all have run.
        return subprocess.CompletedProcess(args, 0, b"word\n" * (len(args) - 8) if args[4:5] == ("sh",) else b"", b"")


class InterruptBeforeTheReceipt(unittest.TestCase):
    def setUp(self):
        self.daemon = FakeDaemon()
        self.state = Path(self.enterContext(tempfile.TemporaryDirectory())) / "db"
        self.owner = db_util._checkout_label(self.state / f"worker-{db_util.WORKER}.cid")
        capture = SimpleNamespace(digest="fictional-digest", bridge=None, migrations=[
            SimpleNamespace(version="0001", name="0001_fictional.sql", source=b"SELECT 1")])
        for name, value in {"_started_id": None, "_started_pid": None, "_last_caller": None,
                            "_frozen": None, "_lease": None, "_capture": lambda: capture,
                            "_run": self.daemon, "_state_dir": lambda: self.state}.items():
            self.enterContext(mock.patch.object(db_util, name, value))
        self.enterContext(mock.patch.object(db_util.time, "sleep"))
        self.enterContext(mock.patch.object(db_util, "_freeze"))
        self.enterContext(mock.patch.object(db_util, "_admin"))
        self.addCleanup(db_util.remove_container)

    def _interrupted_start(self, receipt):
        self.daemon.interrupt = receipt
        with self.assertRaises(KeyboardInterrupt):
            db_util.start_db()
        self.daemon.interrupt = None
        self.assertIsNone(db_util._lease, "the interrupted start kept its lease")

    def test_an_interrupt_before_the_receipt_leaves_no_owned_container(self):
        """The container the daemon created under this lease's own label is removed with its volume (#1536)."""
        for receipt in ("empty", "absent"):
            with self.subTest(receipt=receipt):
                self.daemon.containers.clear()
                self.daemon.ids = iter((FIRST, SECOND))
                self._interrupted_start(receipt)
                self.assertEqual(self.daemon.labelled(self.owner), [],
                                 "an owned container outlived the interrupted start")

    def test_the_next_start_of_the_same_worker_is_not_wedged(self):
        """After the interrupted start, the same checkout and worker start a database again (#1536)."""
        for receipt in ("empty", "absent"):
            with self.subTest(receipt=receipt):
                self.daemon.containers.clear()
                self.daemon.ids = iter((FIRST, SECOND))
                self._interrupted_start(receipt)
                db_util.start_db()
                self.assertEqual(db_util._started_id, SECOND)
                self.assertEqual(self.daemon.labelled(self.owner), [SECOND])
                db_util.remove_container()
                self.assertEqual(self.daemon.labelled(self.owner), [])

    def test_sigkill_absent_receipt_owned_container_is_reclaimed_not_wedged(self):
        """Post-SIGKILL owned container with no .cid receipt on disk is reclaimed cleanly (#3090 R1 [P1-1a])."""
        owner_key, owner_val = self.owner.split("=", 1)
        self.daemon.containers[FIRST] = {
            "name": db_util.CONTAINER,
            "labels": {owner_key: owner_val},
            "running": False,
        }
        self.daemon.ids = iter((SECOND,))
        db_util.start_db()
        self.assertEqual(db_util._started_id, SECOND)
        self.assertEqual(self.daemon.labelled(self.owner), [SECOND])
        db_util.remove_container()
        self.assertEqual(self.daemon.labelled(self.owner), [])

    def test_killed_docker_create_cli_nonzero_exit_cleans_owned_container_and_unblocks_retry(self):
        """Non-zero docker create exit (e.g. CLI SIGKILL -9) after daemon create cleans up and does not wedge (#3090 R1 [P1-1b])."""
        self.daemon.containers.clear()
        self.daemon.ids = iter((FIRST, SECOND))
        self.daemon.interrupt = "sigkill_cli"
        with self.assertRaisesRegex(RuntimeError, "container create failed"):
            db_util.start_db()
        self.daemon.interrupt = None
        self.assertIsNone(db_util._lease)
        self.assertEqual(self.daemon.labelled(self.owner), [])
        db_util.start_db()
        self.assertEqual(db_util._started_id, SECOND)
        self.assertEqual(self.daemon.labelled(self.owner), [SECOND])
        db_util.remove_container()
        self.assertEqual(self.daemon.labelled(self.owner), [])

    def test_failed_remove_container_clears_ownership_prevents_unleased_reuse_and_leaks_nothing(self):
        """Transient rm error in remove_container clears _lease/_started_id/_started_pid/_frozen so stop_db is a no-op and start_db re-acquires lease (#3090 R3)."""
        db_util.start_db()
        db_util._frozen = ("fictional-digest", "fp", None)
        self.assertEqual(db_util._started_id, FIRST)
        self.assertIsNotNone(db_util._lease)
        self.assertTrue(db_util._running_owned())

        self.daemon.fail_rm = True
        with self.assertRaisesRegex(RuntimeError, "transient docker rm failure"):
            db_util.remove_container()
        self.assertIsNone(db_util._lease)
        self.assertIsNone(db_util._started_id)
        self.assertIsNone(db_util._started_pid)
        self.assertIsNone(db_util._frozen)
        self.assertFalse(db_util._running_owned())

        # stop_db() must NOT touch an unleased container.
        db_util._admin.reset_mock()
        db_util.stop_db()
        db_util._admin.assert_not_called()

        # Once Docker recovers, start_db() must re-acquire the lease, reclaim FIRST, start SECOND,
        # and remove_container() must clean up SECOND without leaking.
        self.daemon.fail_rm = False
        db_util.start_db()
        self.assertIsNotNone(db_util._lease)
        self.assertEqual(db_util._lease[0], os.getpid())
        self.assertEqual(db_util._started_id, SECOND)
        self.assertEqual(self.daemon.labelled(self.owner), [SECOND])
        db_util.remove_container()
        self.assertIsNone(db_util._lease)
        self.assertEqual(self.daemon.labelled(self.owner), [])

    def test_failed_rebuild_in_create_container_clears_ownership_state(self):
        """Transient rm error during _create_container rebuild releases lease and clears ownership state (#3090 R3)."""
        db_util.start_db()
        db_util._frozen = ("fictional-digest", "fp", None)
        self.daemon.fail_rm = True
        with self.assertRaisesRegex(RuntimeError, "transient docker rm failure"):
            db_util._create_container("postgres")
        self.assertIsNone(db_util._lease)
        self.assertIsNone(db_util._started_id)
        self.assertIsNone(db_util._started_pid)
        self.assertIsNone(db_util._frozen)
        self.assertFalse(db_util._running_owned())

        db_util._admin.reset_mock()
        db_util.stop_db()
        db_util._admin.assert_not_called()
        self.daemon.fail_rm = False

    def test_peer_sigkill_after_failed_remove_recovers_cleanly_without_wedging(self):
        """After transient rm failure and peer SIGKILL replacement, cleared _started_pid lets _recover_owned_id reclaim peer container (#3090 R3)."""
        db_util.start_db()
        receipt = db_util._lease[2]
        self.daemon.fail_rm = True
        with self.assertRaisesRegex(RuntimeError, "transient docker rm failure"):
            db_util.remove_container()
        self.daemon.fail_rm = False

        # Simulate a peer checkout process acquiring the released flock, replacing FIRST with SECOND,
        # and dying via SIGKILL (leaving SECOND + receipt pointing to SECOND).
        owner_key, owner_val = self.owner.split("=", 1)
        self.daemon.containers.clear()
        self.daemon.containers[SECOND] = {
            "name": db_util.CONTAINER,
            "labels": {owner_key: owner_val},
            "running": True,
        }
        receipt.write_text(SECOND)
        self.daemon.ids = iter((THIRD,))

        db_util.start_db()
        self.assertEqual(db_util._started_id, THIRD)
        self.assertEqual(self.daemon.labelled(self.owner), [THIRD])
        db_util.remove_container()
        self.assertEqual(self.daemon.labelled(self.owner), [])

    def test_remove_started_preserves_started_container_id_in_stderr_on_failure(self):
        """_remove_started() still reports the started container ID on stderr even after remove_container clears _started_id (#3090 R3)."""
        db_util.start_db()
        self.daemon.fail_rm = True
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            db_util._remove_started()
        self.assertIn(FIRST, err.getvalue())
        self.assertIn("transient docker rm failure", err.getvalue())
        self.assertIsNone(db_util._lease)
        self.assertIsNone(db_util._started_id)
        self.daemon.fail_rm = False


if __name__ == "__main__":
    unittest.main()
