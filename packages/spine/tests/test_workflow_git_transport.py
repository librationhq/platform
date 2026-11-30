"""The holder publishes through the ordinary entry using real disposable Git."""

from dataclasses import replace
from functools import partial
import json
import os
import subprocess
import threading
import unittest
from unittest.mock import patch

from packages.spine.tests import test_workflow_transfer as fixture
from tools.workflow_git_transport import GitBranchTransport
from tools.workflow_publisher import ReceiptOperation, publish_workflow
from tools.workflow_transfer import ReceiptComment, ReceiptPending, TransferRefused


class WorkflowGitTransportTest(unittest.TestCase):
    def setUp(self):
        trial = fixture.FictionalWorkflowPublication()
        trial.setUp()
        self.addCleanup(trial.doCleanups)
        self.trial = trial
        environment = patch.dict(os.environ, trial.env, clear=True)
        environment.start()
        self.addCleanup(environment.stop)

        self.target = target = trial.request.transfer
        self.candidate = trial.candidate()
        remote = trial.destination
        self.receiver_blob = trial.git(remote, "hash-object", "-w", "--stdin", stdin="Fictional receiver-only note.\n")
        readme = trial.git(remote, "ls-tree", trial.head, "README.md")
        receiver_tree = trial.git(remote, "mktree",
                                  stdin=f"{readme}\n100644 blob {self.receiver_blob}\treceiver-note.txt\n")
        self.intervening = trial.git(remote, "commit-tree", receiver_tree, "-p", trial.head,
                                     "-m", "Fictional concurrent branch update")
        trial.git(trial.destination, "config", "receive.denyNonFastForwards", "true")
        self.expected = ReceiptComment(
            1, target.repository, target.pull_request, trial.registration.publisher,
            f"Workflow publication receipt for {self.candidate}\n" + json.dumps({
                "repository": target.repository, "pull_request": target.pull_request,
                "destination": target.destination, "expected_head": target.expected_head,
                "commit": self.candidate, "tree": target.tree, "publisher": trial.registration.publisher,
                "paths": [trial.workflow],
            }, sort_keys=True),
        )
        scope = fixture.FictionalGitHubReceiptReads(self.expected).scope
        self.operation = ReceiptOperation(scope, "fictional-registration", trial.registration,
                                          trial.pr, trial.request, trial.grant, self.candidate)
        self.root = trial.publisher.parent
        for folder in ("custody", "witness"):
            (self.root / folder).mkdir()
        fixture._publisher_fixture_state(self.root, "provision", self.operation)
        self.posts = self.root / "posts.db"
        self.pushes = 0
        self.main = "refs/heads/main"
        self.neighbor = "refs/heads/codex/fictional-neighbor"

    def advance_destination_on(self, parent, label="Fictional follow-up commit"):
        trial = self.trial
        remote = trial.destination
        note = trial.git(remote, "hash-object", "-w", "--stdin", stdin=f"{label} on {parent}.\n")
        tree = trial.git(remote, "mktree",
                         stdin=trial.git(remote, "ls-tree", parent) + f"\n100644 blob {note}\tfollow-up.txt\n")
        commit = trial.git(remote, "commit-tree", tree, "-p", parent, "-m", label)
        trial.git(remote, "update-ref", trial.branch, commit, parent)
        return commit, note, tree

    def custody_state(self):
        state = fixture._read_custody_state(self.root / "custody" / "receipt.db")
        digest = fixture._checkpoint_digest(self.operation.binding(), state)
        fixture._compare_checkpoint(self.root / "witness" / "checkpoint.db", self.operation.key(), digest, digest)
        return state

    def assert_oids_outside_snapshot(self, *oids):
        for oid in oids:
            result = subprocess.run(
                ["git", "--no-lazy-fetch", f"--git-dir={self.trial.publisher}", "cat-file", "-e", oid],
                env=self.trial.env, capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)

    def publish(self, *, advance=None, before_push=None, after_push=None, lose_result=False, visible=True,
                operation=None, push_result_override=None, expected_branch_on_scan=None,
                scan_receipt_override=None):
        trial = self.trial
        active_operation = self.operation if operation is None else operation
        url = f"https://github.com/{active_operation.scope.repository}.git"

        def run_git(command):
            self.assertIn("--no-lazy-fetch", command)
            self.assertNotIn("fetch", command)
            if "ls-remote" in command:
                self.assertEqual(command[-3:], ("--", url, self.target.destination))
            pushing = "push" in command
            if pushing:
                self.assertEqual(command[-4:], (
                    f"--force-with-lease={self.target.destination}:{self.target.expected_head}",
                    "--", url, f"{self.candidate}:{self.target.destination}",
                ))
                self.pushes += 1
                if before_push is not None:
                    before_push()
                if advance is not None:
                    trial.git(trial.destination, "update-ref", advance, self.intervening, trial.head)
            result = subprocess.run(
                [str(trial.destination) if arg == url else arg for arg in command],
                env=trial.env, capture_output=True, timeout=10,
            )
            if pushing and push_result_override is not None:
                return push_result_override(command, result)
            if pushing and after_push is not None:
                self.assertEqual(result.returncode, 0)
                after_push()
            if pushing and lose_result:
                self.assertEqual(result.returncode, 0)
                raise subprocess.TimeoutExpired(command, 10)
            return result

        def scan_branch(repo, supplied):
            self.assertEqual(supplied, active_operation)
            self.assertEqual(trial.git(repo, "show", "-s", "--format=%T%n%P", self.candidate).splitlines(),
                             [self.target.tree, trial.head])

        def scan_receipt(repository, pr, body):
            if scan_receipt_override is not None:
                scan_receipt_override(repository, pr, body)
                return
            self.assertEqual((repository, pr, body),
                             (self.expected.repository, self.expected.pull_request, self.expected.body))
            expected_tip = self.candidate if expected_branch_on_scan is None else expected_branch_on_scan()
            self.assertEqual(self.refs()[trial.branch], expected_tip)

        def projection():
            posts = fixture._fictional_posts(self.posts) if visible else []
            return fixture._receipt_projection(active_operation.scope, posts)

        transport = GitBranchTransport(trial.publisher, active_operation, run_git=run_git)
        return publish_workflow(
            active_operation, store=self.root / "custody" / "receipt.db",
            checkpoint=partial(fixture._compare_checkpoint, self.root / "witness" / "checkpoint.db"),
            read_destination=transport.read_destination, update_branch=transport.update_branch,
            scan_branch=scan_branch, scan_receipt=scan_receipt,
            graphql=lambda q, v: projection().graphql(q, v), rest_get=lambda route: projection().rest(route),
            post=partial(fixture._post_fictional_comment, self.posts),
        )

    def refs(self):
        return dict(line.split() for line in self.trial.refs(self.trial.destination).splitlines())

    def assert_receiver_note_stays_outside_snapshot(self):
        for oid in (self.receiver_blob, self.intervening):
            result = subprocess.run(
                ["git", "--no-lazy-fetch", f"--git-dir={self.trial.publisher}", "cat-file", "-e", oid],
                env=self.trial.env, capture_output=True,
            )
            self.assertNotEqual(result.returncode, 0)

    def test_lost_branch_result_recovers_one_receipt_and_preserves_other_writer(self):
        self.assert_receiver_note_stays_outside_snapshot()
        with self.assertRaisesRegex(ReceiptPending, "exact Git branch update"):
            self.publish(advance=self.neighbor, lose_result=True)
        self.assertEqual(self.refs(), {
            self.main: self.trial.head, self.neighbor: self.intervening, self.trial.branch: self.candidate,
        })
        self.assertEqual(fixture._fictional_posts(self.posts), [])
        self.assertEqual((self.publish(), self.publish(), self.pushes), (1, 1, 1))
        self.assert_receiver_note_stays_outside_snapshot()
        self.assertEqual(fixture._fictional_posts(self.posts), [
            (1, self.expected.repository, self.expected.pull_request, self.expected.body),
        ])

    def test_other_writer_at_destination_prevents_stale_publish(self):
        self.assert_receiver_note_stays_outside_snapshot()
        with self.assertRaisesRegex(ReceiptPending, "exact Git branch update"):
            self.publish(advance=self.trial.branch)
        with self.assertRaisesRegex(TransferRefused, "destination branch is no longer at the expected head"):
            self.publish()
        self.assertEqual(self.pushes, 1)
        self.assert_receiver_note_stays_outside_snapshot()
        self.assertEqual(self.refs(), {
            self.main: self.trial.head, self.neighbor: self.trial.head, self.trial.branch: self.intervening,
        })
        self.assertEqual(fixture._fictional_posts(self.posts), [])
        self.assertEqual(self.custody_state(), "ready")

    def test_other_writer_immediately_after_confirmed_push_recovers_receipt_and_keeps_newer_commit(self):
        moved = {}

        def advance_after_push():
            commit, note, tree = self.advance_destination_on(self.candidate, "Fictional commit after push")
            moved.update(commit=commit, note=note, tree=tree)

        receipt = self.publish(
            after_push=advance_after_push,
            expected_branch_on_scan=lambda: moved["commit"],
        )
        self.assertEqual(receipt, 1)
        self.assertEqual(self.publish(), 1)
        self.assertEqual(self.pushes, 1)
        self.assertEqual(self.custody_state(), "receipt:1")
        self.assertEqual(self.refs()[self.trial.branch], moved["commit"])
        self.assertEqual(fixture._fictional_posts(self.posts), [
            (1, self.expected.repository, self.expected.pull_request, self.expected.body),
        ])
        self.assert_receiver_note_stays_outside_snapshot()
        self.assert_oids_outside_snapshot(moved["commit"], moved["note"], moved["tree"])

    def test_lost_acknowledgment_then_other_writer_reports_pending_truthfully_without_second_write(self):
        with self.assertRaisesRegex(ReceiptPending, "exact Git branch update"):
            self.publish(lose_result=True)
        self.assertEqual(self.custody_state(), "publishing")
        moved, note, tree = self.advance_destination_on(self.candidate, "Fictional commit after lost ack")
        with self.assertRaisesRegex(ReceiptPending, "unconfirmed"):
            self.publish()
        self.assertEqual(self.pushes, 1)
        self.assertEqual(self.custody_state(), "publishing")
        self.assertEqual(self.refs()[self.trial.branch], moved)
        self.assertEqual(fixture._fictional_posts(self.posts), [])
        self.assert_receiver_note_stays_outside_snapshot()
        self.assert_oids_outside_snapshot(moved, note, tree)

    def test_read_only_repeat_after_recorded_receipt_and_newer_commit_returns_saved_receipt(self):
        self.assertEqual(self.publish(), 1)
        moved, note, tree = self.advance_destination_on(self.candidate, "Fictional follow-up after receipt")
        self.assertEqual(self.publish(), 1)
        self.assertEqual(self.pushes, 1)
        self.assertEqual(self.custody_state(), "receipt:1")
        self.assertEqual(self.refs()[self.trial.branch], moved)
        self.assertEqual(fixture._fictional_posts(self.posts), [
            (1, self.expected.repository, self.expected.pull_request, self.expected.body),
        ])
        self.assert_receiver_note_stays_outside_snapshot()
        self.assert_oids_outside_snapshot(moved, note, tree)

    def test_other_writer_during_delayed_receipt_recovers_when_visible_without_duplicate_write(self):
        with self.assertRaisesRegex(ReceiptPending, "PR receipt not confirmed"):
            self.publish(visible=False)
        self.assertEqual(self.custody_state(), "reserved")
        moved, note, tree = self.advance_destination_on(self.candidate, "Fictional commit while receipt delayed")
        with self.assertRaisesRegex(ReceiptPending, "PR receipt not confirmed"):
            self.publish(visible=False)
        self.assertEqual(self.publish(visible=True), 1)
        self.assertEqual(self.pushes, 1)
        self.assertEqual(self.custody_state(), "receipt:1")
        self.assertEqual(self.refs()[self.trial.branch], moved)
        self.assertEqual(fixture._fictional_posts(self.posts), [
            (1, self.expected.repository, self.expected.pull_request, self.expected.body),
        ])
        self.assert_oids_outside_snapshot(moved, note, tree)

    def test_non_lease_push_failure_never_rolls_back_publishing_custody(self):
        truncated = lambda command, _result: subprocess.CompletedProcess(
            command, 1, f"To {self.trial.destination}\n!\t{self.candidate}:{self.trial.branch}\t[rejected] (stale info)\n".encode(), b"",
        )
        with self.assertRaisesRegex(ReceiptPending, "exact Git branch update"):
            self.publish(advance=self.trial.branch, push_result_override=truncated)
        self.assertEqual(self.custody_state(), "publishing")
        with self.assertRaisesRegex(ReceiptPending, "unconfirmed"):
            self.publish()
        self.assertEqual(self.pushes, 1)
        self.assertEqual(fixture._fictional_posts(self.posts), [])

    def test_revoked_registration_still_refuses_after_destination_moves(self):
        self.assertEqual(self.publish(), 1)
        self.advance_destination_on(self.candidate, "Fictional commit before revocation")
        revoked = replace(self.operation, registration=replace(self.operation.registration, active=False))
        with self.assertRaisesRegex(TransferRefused, "active registration"):
            self.publish(operation=revoked)

    def test_fresh_attempts_stale_rejection_never_rolls_back_another_publishers_landed_write(self):
        second_errors = []

        def concurrent_publisher_lands_and_loses_ack():
            if second_errors:
                return
            try:
                self.publish(lose_result=True)
            except ReceiptPending as error:
                second_errors.append(error)
            self.advance_destination_on(self.candidate, "Fictional follow-up after second publisher")

        with self.assertRaisesRegex(ReceiptPending, "custody advanced"):
            self.publish(before_push=concurrent_publisher_lands_and_loses_ack)
        self.assertEqual(len(second_errors), 1)
        self.assertEqual(self.custody_state(), "publishing:2")
        with self.assertRaisesRegex(ReceiptPending, "unconfirmed"):
            self.publish()
        self.assertEqual(self.custody_state(), "publishing:2")
        self.assertEqual(fixture._fictional_posts(self.posts), [])

    def test_retrys_stale_rejection_never_rolls_back_first_attempts_landed_write(self):
        first_at_push, release_first, first_done = threading.Event(), threading.Event(), threading.Event()
        first_errors = []

        def first_waits():
            first_at_push.set()
            self.assertTrue(release_first.wait(30))

        def run_first():
            try:
                self.publish(before_push=first_waits, lose_result=True)
            except ReceiptPending as error:
                first_errors.append(error)
            finally:
                first_done.set()

        def let_first_land_then_advance():
            release_first.set()
            self.assertTrue(first_done.wait(30))
            self.advance_destination_on(self.candidate, "Fictional follow-up after first publisher")

        thread = threading.Thread(target=run_first)
        thread.start()
        self.addCleanup(thread.join, 30)
        self.addCleanup(release_first.set)
        self.assertTrue(first_at_push.wait(30))
        self.assertEqual(self.custody_state(), "publishing")
        with self.assertRaisesRegex(ReceiptPending, "exact Git branch update"):
            self.publish(before_push=let_first_land_then_advance)
        thread.join(30)
        self.assertEqual(len(first_errors), 1)
        self.assertEqual(self.custody_state(), "publishing:2")
        with self.assertRaisesRegex(ReceiptPending, "unconfirmed"):
            self.publish()
        self.assertEqual(fixture._fictional_posts(self.posts), [])

    def test_recorded_publication_refuses_second_push_if_branch_returns_to_expected_head(self):
        def refuse_receipt_scan(_repository, _pr, _body):
            raise TransferRefused("fictional receipt scan unavailable")

        with self.assertRaisesRegex(TransferRefused, "receipt scan unavailable"):
            self.publish(scan_receipt_override=refuse_receipt_scan)
        self.assertEqual((self.custody_state(), self.refs()[self.trial.branch], self.pushes),
                         ("published", self.candidate, 1))
        self.trial.git(self.trial.destination, "update-ref", self.trial.branch, self.trial.head, self.candidate)
        with self.assertRaisesRegex(ReceiptPending, "already attempted"):
            self.publish()
        self.assertEqual((self.custody_state(), self.refs()[self.trial.branch], self.pushes),
                         ("published", self.trial.head, 1))
        self.assertEqual(fixture._fictional_posts(self.posts), [])

    def test_retry_attempt_that_lands_advances_to_published_and_records_receipt(self):
        def fail_without_updating(command, _result):
            self.trial.git(self.trial.destination, "update-ref", self.trial.branch, self.trial.head, self.candidate)
            return subprocess.CompletedProcess(command, 1, b"", b"transient error\n")

        with self.assertRaisesRegex(ReceiptPending, "exact Git branch update"):
            self.publish(push_result_override=fail_without_updating)
        self.assertEqual(self.custody_state(), "publishing")
        self.assertEqual(self.refs()[self.trial.branch], self.trial.head)
        observed_before_retry_push = []
        receipt = self.publish(before_push=lambda: observed_before_retry_push.append(self.custody_state()))
        self.assertEqual(observed_before_retry_push, ["publishing:2"])
        self.assertEqual(receipt, 1)
        self.assertEqual(self.custody_state(), "receipt:1")
        self.assertEqual(self.refs()[self.trial.branch], self.candidate)
        self.assertEqual(fixture._fictional_posts(self.posts), [
            (1, self.expected.repository, self.expected.pull_request, self.expected.body),
        ])
