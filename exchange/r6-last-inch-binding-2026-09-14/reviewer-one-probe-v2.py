"""Reviewer-owned bounded witnesses; no candidate or product files are changed."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import threading
import unittest
import uuid
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WORKER = 4261
CONTAINER = f"spine-intake-test-pg-{WORKER}"
PORT = 5501 + WORKER
sys.path.insert(0, str(ROOT))
sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
os.environ["SPINE_TEST_WORKER"] = str(WORKER)
manifest = json.loads((HERE / "source-manifest.json").read_text())
assert hashlib.sha256((HERE / "candidate.patch").read_bytes()).hexdigest() == manifest["patch_sha256"]
for name, digests in manifest["files"].items():
    source = ROOT / name
    if digests["source_sha256"] is None:
        assert not source.exists(), name
    else:
        assert hashlib.sha256(source.read_bytes()).hexdigest() == digests["source_sha256"], name
    assert hashlib.sha256((HERE / "files" / name).read_bytes()).hexdigest() == digests["candidate_sha256"], name
names = subprocess.check_output(["docker", "ps", "-a", "--format", "{{.Names}}"], text=True).splitlines()
assert CONTAINER not in names, "Reviewer worker already occupied; no cleanup authorized"
with socket.socket() as available:
    available.bind(("127.0.0.1", PORT))


def load(name, relative):
    spec = importlib.util.spec_from_file_location(name, HERE / "files" / relative)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


import packages.spine.notify as notify
notify.restore_reach_review = load("packages.spine.notify.restore_reach_review", "packages/spine/notify/restore_reach_review.py")
notify.restore_reach = load("packages.spine.notify.restore_reach", "packages/spine/notify/restore_reach.py")
import packages.spine.api as api
api.console_api = load("packages.spine.api.console_api", "packages/spine/api/console_api.py")
import packages.spine.tests as tests
tests.test_console_escalations = load("packages.spine.tests.test_console_escalations", "packages/spine/tests/test_console_escalations.py")
candidate_tests = load("packages.spine.tests.reviewer_one_fixture", "packages/spine/tests/test_restore_reach_review.py")
from packages.spine.tests import db_util
from fastapi.testclient import TestClient
from packages.spine.api.app import app

original_run = db_util._run


def bounded_run(*command, **kwargs):
    if command[:3] == ("docker", "run", "-d"):
        command = list(command)
        command[3:3] = ["--pull=never", "--memory=1g", "--cpus=2", "--pids-limit=256",
                         "--label", "libration.review=r6-review-one"]
        command[command.index("-p") + 1] = f"127.0.0.1:{PORT}:5432"
    return original_run(*command, **kwargs)


db_util._run = bounded_run


class IndependentWitnesses(unittest.TestCase):
    setUpClass = classmethod(candidate_tests.RestoreReachReview.setUpClass.__func__)
    tearDownClass = classmethod(candidate_tests.RestoreReachReview.tearDownClass.__func__)
    for helper in ("setUp", "_notice", "_row", "_a_task_on_the_seat", "_sign_in",
                   "_task_row", "_staged", "_task", "_review", "_close", "_unchanged"):
        locals()[helper] = getattr(candidate_tests.RestoreReachReview, helper)

    def test_hidden_card_rebinding_refuses_unchanged_public_context(self):
        task = self._task()
        reviewed = self._review(task)
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES (%s, 'triaged') RETURNING card_id", (db_util.TENANT,))
            replacement = str(cur.fetchone()[0])
            cur.execute("INSERT INTO spine.audiences (tenant_id, card_id, audience_idx) SELECT tenant_id, %s, audience_idx FROM spine.notices WHERE tenant_id = %s AND notice_id = %s",
                        (replacement, db_util.TENANT, reviewed["task"]["notice_id"]))
            cur.execute("UPDATE spine.notices SET card_id = %s WHERE tenant_id = %s AND notice_id = %s",
                        (replacement, db_util.TENANT, reviewed["task"]["notice_id"]))
        denied = self._close(task, reviewed)
        self.assertEqual(denied.status_code, 409, denied.text)
        self._unchanged(task)
        renewed = self._review(task)
        self.assertEqual(renewed["task"], reviewed["task"])
        self.assertEqual(renewed["actor"], reviewed["actor"])
        self.assertNotEqual(renewed["commitment"], reviewed["commitment"])
        accepted = self._close(task, renewed)
        self.assertEqual(accepted.status_code, 200, accepted.text)
        with self.conn.cursor() as cur:
            cur.execute("SELECT card_id FROM spine.event_staging WHERE tenant_id = %s AND literal = 'restore_reach.resolved' AND payload->>'task_id' = %s",
                        (db_util.TENANT, task))
            self.assertEqual([str(row[0]) for row in cur.fetchall()], [replacement])

    def test_overlapping_confirmations_close_once_and_stage_once(self):
        task = self._task()
        reviewed = self._review(task)
        clients = [TestClient(app), TestClient(app)]
        for client in clients:
            client.cookies.update(self.client.cookies)
        held, release, second_entered = threading.Event(), threading.Event(), threading.Event()
        first_completed, second_completed = threading.Event(), threading.Event()
        original_verify = notify.restore_reach.verify_restore_reach_review
        original_resolve = api.console_api.resolve_restore_reach_task
        lock = threading.Lock()
        entered = 0
        outcomes = [None, None]

        def resolver(*args, **kwargs):
            nonlocal entered
            with lock:
                entered += 1
                if entered == 2:
                    second_entered.set()
            return original_resolve(*args, **kwargs)

        def verified(*args, **kwargs):
            original_verify(*args, **kwargs)
            held.set()
            if not release.wait(15):
                raise AssertionError("reviewer did not release the first transaction")

        def confirm(index):
            try:
                outcomes[index] = clients[index].post(
                    f"/api/console/escalations/{task}/resolve",
                    json={"reason": reviewed["reason"], "review_commitment": reviewed["commitment"]})
            except BaseException as error:
                outcomes[index] = error
            finally:
                (first_completed if index == 0 else second_completed).set()

        threads = [threading.Thread(target=confirm, args=(index,)) for index in range(2)]
        try:
            with patch.object(notify.restore_reach, "verify_restore_reach_review", verified), patch.object(api.console_api, "resolve_restore_reach_task", resolver):
                threads[0].start()
                try:
                    self.assertTrue(held.wait(15), "first confirmation did not reach locked verification")
                    threads[1].start()
                    self.assertTrue(second_entered.wait(15), "second confirmation did not enter the resolver")
                    self.assertFalse(first_completed.is_set())
                    self.assertFalse(second_completed.is_set())
                finally:
                    release.set()
                    for thread in threads:
                        if thread.ident is not None:
                            thread.join(15)
            self.assertTrue(all(not thread.is_alive() for thread in threads))
            for outcome in outcomes:
                if isinstance(outcome, BaseException):
                    raise outcome
            self.assertEqual([outcome.status_code for outcome in outcomes], [200, 409])
            self.assertIn("already closed", outcomes[1].text)
            self.assertEqual(len(self._staged(task)), 1)
            self.assertEqual(self._task_row(task)[1:], (reviewed["actor"]["handle"], reviewed["reason"]))
        finally:
            release.set()
            for client in clients:
                client.close()


result = None
try:
    print(json.dumps({"python": sys.version, "worker": WORKER, "candidate_patch_sha256": manifest["patch_sha256"]}), flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(IndependentWitnesses))
finally:
    inspection = subprocess.run(["docker", "inspect", "--format", '{{index .Config.Labels "libration.review"}}', CONTAINER], text=True, capture_output=True)
    if inspection.returncode == 0:
        assert inspection.stdout.strip() == "r6-review-one", "Container ownership changed; refusing cleanup"
        subprocess.run(["docker", "rm", "-f", "-v", CONTAINER], text=True, capture_output=True, check=True)
    remaining = subprocess.check_output(["docker", "ps", "-a", "--format", "{{.Names}}"], text=True).splitlines()
    assert CONTAINER not in remaining
    print("Reviewer-owned PostgreSQL container absent after exact cleanup.", flush=True)
raise SystemExit(0 if result is not None and result.wasSuccessful() else 1)
