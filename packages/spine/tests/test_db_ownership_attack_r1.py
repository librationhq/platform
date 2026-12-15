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


class FakeDaemon:
    """Containers by ID: name and labels. `create` follows the CLI's receipt order."""

    def __init__(self):
        self.containers = {}
        self.ids = iter((FIRST, SECOND))
        self.interrupt = None  # None, "empty", "absent", or "sigkill_cli"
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
        return subprocess.CompletedProcess(args, 0, b"", b"")  # exec: ready, migrations apply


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


if __name__ == "__main__":
    unittest.main()
